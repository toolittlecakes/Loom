use std::ops::Range;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Run<T> {
    pub range: Range<usize>,
    pub value: T,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Marks<T> {
    runs: Vec<Run<T>>,
}
impl<T> Default for Marks<T> {
    fn default() -> Self {
        Self { runs: Vec::new() }
    }
}
impl<T: Eq + Clone> Marks<T> {
    pub fn runs(&self) -> &[Run<T>] {
        &self.runs
    }
    pub fn at(&self, index: usize) -> Option<&Run<T>> {
        self.runs
            .get(self.runs.partition_point(|r| r.range.end <= index))
            .filter(|run| run.range.start <= index)
    }
    fn remove(&mut self, range: Range<usize>) -> usize {
        let start = self.runs.partition_point(|r| r.range.end <= range.start);
        let Some(first) = self.runs.get_mut(start) else {
            return start;
        };
        if first.range.start >= range.end {
            return start;
        }
        if first.range.start < range.start && first.range.end > range.end {
            let tail = Run {
                range: range.end..first.range.end,
                value: first.value.clone(),
            };
            first.range.end = range.start;
            self.runs.insert(start + 1, tail);
            return start + 1;
        }
        let mut left = start;
        if first.range.start < range.start {
            first.range.end = range.start;
            left += 1;
        }
        let right = left + self.runs[left..].partition_point(|r| r.range.end <= range.end);
        if let Some(last) = self.runs.get_mut(right) {
            last.range.start = last.range.start.max(range.end);
        }
        self.runs.drain(left..right);
        left
    }
    pub fn clear(&mut self, range: Range<usize>) {
        if !range.is_empty() {
            self.remove(range);
        }
    }
    pub fn set(&mut self, range: Range<usize>, value: T) {
        if range.is_empty()
            || self
                .at(range.start)
                .is_some_and(|r| r.value == value && r.range.end >= range.end)
        {
            return;
        }
        let i = self.remove(range.clone());
        let left =
            i > 0 && self.runs[i - 1].value == value && self.runs[i - 1].range.end == range.start;
        let right = self
            .runs
            .get(i)
            .is_some_and(|r| r.value == value && r.range.start == range.end);
        if left {
            self.runs[i - 1].range.end = if right {
                self.runs.remove(i).range.end
            } else {
                range.end
            };
        } else if right {
            self.runs[i].range.start = range.start;
        } else {
            self.runs.insert(i, Run { range, value });
        }
    }
    pub fn edit(&mut self, range: Range<usize>, length: usize) {
        if self.runs.is_empty() || range.start > range.end || range.is_empty() && length == 0 {
            return;
        }
        let old = range.len();
        let i = self.remove(range);
        if old != length {
            for r in &mut self.runs[i..] {
                r.range.start = (r.range.start - old).saturating_add(length);
                r.range.end = (r.range.end - old).saturating_add(length);
            }
        }
        if length == 0
            && i > 0
            && i < self.runs.len()
            && self.runs[i - 1].range.end == self.runs[i].range.start
            && self.runs[i - 1].value == self.runs[i].value
        {
            self.runs[i - 1].range.end = self.runs.remove(i).range.end;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn mark_split_and_join() {
        let mut marks = Marks::default();
        marks.set(0..8, 1);
        marks.set(3..5, 2);
        marks.clear(4..6);
        assert_eq!(
            marks.runs(),
            [
                Run {
                    range: 0..3,
                    value: 1
                },
                Run {
                    range: 3..4,
                    value: 2
                },
                Run {
                    range: 6..8,
                    value: 1
                }
            ]
        );
        assert!(marks.at(5).is_none());
        marks.set(3..6, 1);
        assert_eq!(marks.at(1).unwrap().range, 0..8);
        marks.edit(2..2, 4);
        assert_eq!(marks.at(8).unwrap().range, 6..12);
        marks.edit(2..6, 0);
        assert_eq!(
            marks.runs(),
            [Run {
                range: 0..8,
                value: 1
            }]
        );
    }
}
