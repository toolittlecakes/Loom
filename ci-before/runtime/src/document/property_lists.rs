use super::*;

#[derive(Clone, Copy, Default)]
struct Entry {
    start: u32,
    length: u32,
    constants: u32,
    properties: TableRange,
}

pub(super) struct PropertyLists {
    recent: Vec<[u32; 2]>,
    slots: Vec<u32>,
    entries: Vec<Entry>,
    missed: usize,
    #[cfg(test)]
    hits: usize,
}

impl PropertyLists {
    pub(super) fn new(nodes: usize) -> Self {
        let count = nodes.clamp(8, 1024).next_power_of_two();
        Self {
            recent: vec![[0; 2]; count],
            slots: vec![0; (nodes * 2).max(16).next_power_of_two()],
            entries: vec![Entry::default()],
            missed: 0,
            #[cfg(test)]
            hits: 0,
        }
    }

    fn bucket(&self, input: &[u8], start: usize, count: u32) -> usize {
        let end = start + 3 * (count as usize - 1);
        if end + 4 > input.len() {
            return 0;
        }
        let read = |i: usize| {
            u32::from_le_bytes([input[i], input[i + 1], input[i + 2], input[i + 3]]) as u64
        };
        let bits = (read(start) << 32) | read(end);
        (bits.wrapping_mul(0x9e3779b97f4a7c15) >> 54) as usize & (self.recent.len() - 1)
    }

    fn recall(&mut self, r: &mut Reader<'_>, start: usize, bucket: usize) -> Option<TableRange> {
        if self.missed >= 2048 {
            return None;
        }
        let recent = &mut self.recent[bucket];
        for i in 0..2 {
            let entry = self.entries[recent[i] as usize];
            let length = entry.length as usize;
            if length == 0 {
                break;
            }
            if entry.constants as usize > r.values_left || length > r.input.len() - start {
                continue;
            }
            let old = entry.start as usize;
            if r.input[old..old + length] != r.input[start..start + length] {
                self.missed += r.input[old..old + length]
                    .iter()
                    .rev()
                    .zip(r.input[start..start + length].iter().rev())
                    .take_while(|(x, y)| x == y)
                    .take(2048)
                    .count();
                continue;
            }
            self.missed = self.missed.saturating_sub(length);
            r.position = start + length;
            r.values_left -= entry.constants as usize;
            recent.swap(0, i);
            #[cfg(test)]
            {
                self.hits += 1;
            }
            return Some(entry.properties);
        }
        None
    }

    pub(super) fn read(
        &mut self,
        r: &mut Reader<'_>,
        c: &Counts,
        out: &mut Vec<Property>,
    ) -> Result<TableRange> {
        let start = r.position;
        let count = r.uint(64)?;
        if count == 0 {
            return Ok(TableRange::default());
        }
        let bucket = self.bucket(r.input, start, count);
        if let Some(range) = self.recall(r, start, bucket) {
            return Ok(range);
        }
        let mut properties = TableRange {
            start: out.len() as u32,
            count,
        };
        let before = r.values_left;
        r.properties(c, count, out)?;
        let bytes = &r.input[start..r.position];
        let mut hasher = crate::hashing::WordHasher::default();
        use std::hash::Hasher;
        hasher.write(bytes);
        let mask = self.slots.len() - 1;
        let mut slot = hasher.finish() as usize & mask;
        let mut known = 0;
        for _ in 0..16 {
            let candidate = self.slots[slot];
            if candidate == 0 {
                self.slots[slot] = self.entries.len() as u32;
                break;
            }
            let entry = self.entries[candidate as usize];
            let offset = entry.start as usize;
            if entry.length as usize == bytes.len()
                && r.input[offset..offset + bytes.len()] == *bytes
            {
                known = candidate;
                break;
            }
            slot = (slot + 1) & mask;
        }
        if known == 0 {
            known = self.entries.len() as u32;
            self.entries.push(Entry {
                start: start as u32,
                length: bytes.len() as u32,
                constants: (before - r.values_left) as u32,
                properties,
            });
        } else {
            out.truncate(properties.start as usize);
            properties = self.entries[known as usize].properties;
        }
        let recent = &mut self.recent[bucket];
        recent[1] = recent[0];
        recent[0] = known;
        Ok(properties)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const COUNTS: Counts = Counts {
        slots: 0,
        functions: 0,
        expressions: 0,
        actions: 0,
    };

    fn reader(input: &[u8]) -> Reader<'_> {
        Reader::new(input, DecodeProfile::Standard).unwrap()
    }

    #[test]
    fn lists_with_shared_prefixes_keep_distinct_values_and_share_equal_ranges() {
        let mut bytes = b"LOOM\x04\0\0".to_vec();
        for i in 0..1500 {
            bytes.extend([2, 10, 0, 3, ((i * 31) % 80) as u8, 11, 0, 3, 6]);
            bytes.push(0);
        }
        let mut r = reader(&bytes);
        let mut pool = PropertyLists::new(3000);
        let mut out = Vec::new();
        let mut first = [None; 80];
        for i in 0..1500 {
            let index = (i * 31) % 80;
            let range = pool.read(&mut r, &COUNTS, &mut out).unwrap();
            assert_eq!(*first[index].get_or_insert(range), range);
            assert_eq!(
                range.slice(&out).unwrap()[0].value,
                PropertyValue::Constant(Value::Int((index as i64 >> 1) ^ -(index as i64 & 1)))
            );
            assert_eq!(pool.read(&mut r, &COUNTS, &mut out).unwrap().count, 0);
        }
        assert_eq!(out.len(), 160);
        assert_eq!(r.values_left, (1 << 20) - 3000);
        assert_eq!(r.position, bytes.len());
    }

    #[test]
    fn recall_requires_all_encoded_bytes_and_the_whole_value_budget() {
        let list = [1, 10, 0, 6, 2, 3, 2, 3, 4];
        let mut bytes = b"LOOM\x04\0\0".to_vec();
        bytes.extend(list);
        let second = bytes.len();
        bytes.extend(list);
        for end in second..=bytes.len() {
            for budget in 0..=3 {
                let mut r = reader(&bytes[..end]);
                let mut pool = PropertyLists::new(2);
                let mut out = Vec::new();
                let first = pool.read(&mut r, &COUNTS, &mut out).unwrap();
                r.values_left = budget;
                let got = pool.read(&mut r, &COUNTS, &mut out);
                let mut direct = reader(&bytes[..end]);
                direct.position = second;
                direct.values_left = budget;
                let expected = PropertyLists::new(1).read(&mut direct, &COUNTS, &mut Vec::new());
                if end == bytes.len() && budget == 3 {
                    assert_eq!(got.unwrap(), first);
                    assert_eq!(out.len(), 1);
                } else {
                    assert_eq!(got.unwrap_err(), expected.unwrap_err());
                }
                assert_eq!(r.values_left, direct.values_left);
                assert_eq!(r.position, direct.position);
            }
        }
    }
    #[test]
    fn the_two_newest_lists_with_matching_headers_are_recalled_with_bounded_work() {
        fn recalled(sequence: &[u8], suffix: usize) -> Vec<bool> {
            let mut bytes = b"LOOM\x04\0\0".to_vec();
            for &n in sequence {
                bytes.extend([
                    1,
                    10,
                    0,
                    6,
                    ((suffix + 1) as u8 & 127) | 128,
                    ((suffix + 1) >> 7) as u8,
                    3,
                    n,
                ]);
                bytes.extend(std::iter::repeat_n(1, suffix));
            }
            let mut r = reader(&bytes);
            let mut pool = PropertyLists::new(sequence.len());
            let mut out = Vec::new();
            sequence
                .iter()
                .map(|_| {
                    let hits = pool.hits;
                    let before = r.values_left;
                    pool.read(&mut r, &COUNTS, &mut out).unwrap();
                    assert_eq!(r.values_left, before - suffix - 2);
                    pool.hits > hits
                })
                .collect()
        }
        assert_eq!(
            recalled(&[8, 10, 12, 10, 14, 10, 12], 8),
            [false, false, false, true, false, true, false]
        );
        assert_eq!(recalled(&[8, 10, 8], 2000), [false, false, true]);
        assert_eq!(recalled(&[8, 10, 8], 2100), [false, false, false]);
        assert_eq!(
            recalled(&[8, 10, 8, 10, 8, 10], 1000),
            [false, false, true, true, true, true]
        );
    }
}
