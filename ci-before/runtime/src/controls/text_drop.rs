use super::{
    Point,
    keyboard::{COMMAND, OPTION},
};
use std::ops::Range;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Default)]
pub enum Action {
    #[default]
    None,
    Copy,
    Move,
    Generic,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Default)]
pub struct Offer {
    pub copy: bool,
    pub movable: bool,
    pub generic: bool,
}

impl Offer {
    pub fn local(flags: u32) -> Self {
        Self {
            copy: true,
            movable: flags & (OPTION | COMMAND) == 0,
            generic: false,
        }
    }
    pub fn action(self, same: bool) -> Action {
        if same && self.movable {
            Action::Move
        } else if self.copy {
            Action::Copy
        } else if self.generic {
            Action::Generic
        } else {
            Action::None
        }
    }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct DragOffer {
    pub copy: bool,
    pub movable: bool,
    pub delete: bool,
}
pub fn offer(within: bool, editable: bool) -> DragOffer {
    DragOffer {
        copy: true,
        movable: editable && within,
        delete: editable && !within,
    }
}
pub fn service(sends: Option<bool>, returns: Option<bool>, selected: bool, editable: bool) -> bool {
    (sends.is_some() || returns.is_some())
        && sends.is_none_or(|s| s && selected)
        && returns.is_none_or(|r| r && editable)
}
pub fn inside(index: usize, dragged: Option<&Range<usize>>) -> bool {
    dragged.is_some_and(|r| index > r.start && index < r.end)
}
pub fn after_removal(index: usize, dragged: &Range<usize>) -> usize {
    if index >= dragged.end {
        index - dragged.len()
    } else {
        index
    }
}
pub fn follow(
    dragged: Range<usize>,
    old: &Range<usize>,
    new_length: usize,
) -> Option<Range<usize>> {
    if old.end <= dragged.start {
        let start = (dragged.start - old.len()).checked_add(new_length)?;
        Some(start..start.checked_add(dragged.len())?)
    } else if old.start >= dragged.end {
        Some(dragged)
    } else {
        None
    }
}
pub fn removed(dragged: Option<Range<usize>>, moved: bool, length: usize) -> Option<Range<usize>> {
    dragged.filter(|r| moved && r.end <= length)
}

#[derive(Debug, Default, Clone)]
pub struct Hit {
    pub point: Point,
    pub index: usize,
    pub upstream: bool,
    pub in_selection: bool,
    pub word: Range<usize>,
    pub paragraph: Range<usize>,
}
#[derive(Debug, Default, Clone, Copy)]
enum Unit {
    #[default]
    Character,
    Word,
    Paragraph,
}
impl Hit {
    fn target(&self, unit: Unit) -> Range<usize> {
        match unit {
            Unit::Word => self.word.clone(),
            Unit::Paragraph => self.paragraph.clone(),
            Unit::Character => self.index..self.index,
        }
    }
}
#[derive(Debug)]
struct Pending {
    start: Point,
    range: Range<usize>,
    index: usize,
    upstream: bool,
}
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Effect {
    Select {
        anchor: usize,
        head: usize,
        upstream: bool,
    },
    StartDrag(Range<usize>),
    None,
}
#[derive(Debug, Default)]
pub struct Pointer {
    unit: Unit,
    origin: Option<Range<usize>>,
    pending: Option<Pending>,
    dragged: Option<Range<usize>>,
    pub drop_caret: Option<usize>,
    pub autoscroll_at: Option<f64>,
}

impl Pointer {
    pub fn down(
        &mut self,
        hit: &Hit,
        clicks: usize,
        shift: bool,
        anchor: usize,
        selection: Range<usize>,
    ) -> Effect {
        self.pending = None;
        self.autoscroll_at = None;
        self.unit = match clicks {
            2 => Unit::Word,
            3.. => Unit::Paragraph,
            _ => Unit::Character,
        };
        let mut origin = hit.target(self.unit);
        if matches!(self.unit, Unit::Character) {
            if !shift && hit.in_selection {
                self.pending = Some(Pending {
                    start: hit.point,
                    range: selection,
                    index: hit.index,
                    upstream: hit.upstream,
                });
                self.origin = None;
                return Effect::None;
            }
            if shift {
                origin = anchor..anchor
            }
        }
        let effect = Effect::Select {
            anchor: origin.start,
            head: if matches!(self.unit, Unit::Character) {
                hit.index
            } else {
                origin.end
            },
            upstream: matches!(self.unit, Unit::Character) && !shift && hit.upstream,
        };
        self.origin = Some(origin);
        effect
    }
    pub fn drag(&mut self, hit: &Hit, outside: bool, now: f64) -> Effect {
        if let Some(p) = &self.pending {
            if (hit.point.x - p.start.x).hypot(hit.point.y - p.start.y) >= 3.0 {
                let r = p.range.clone();
                self.pending = None;
                self.dragged = Some(r.clone());
                return Effect::StartDrag(r);
            }
            return Effect::None;
        }
        let Some(origin) = &self.origin else {
            return Effect::None;
        };
        if !outside {
            self.autoscroll_at = None
        } else if self.autoscroll_at.is_none_or(|t| now >= t) {
            self.autoscroll_at = Some(now + 0.05)
        }
        let target = hit.target(self.unit);
        let start = origin.start.min(target.start);
        let end = origin.end.max(target.end);
        let (anchor, head) = if target.start < origin.start {
            (end, start)
        } else {
            (start, end)
        };
        Effect::Select {
            anchor,
            head,
            upstream: false,
        }
    }
    pub fn up(&mut self) -> Effect {
        self.origin = None;
        self.autoscroll_at = None;
        self.pending
            .take()
            .map_or(Effect::None, |p| Effect::Select {
                anchor: p.index,
                head: p.index,
                upstream: p.upstream,
            })
    }
    pub fn edited(&mut self, old: Range<usize>, length: usize) {
        if let Some(r) = self.dragged.take() {
            self.dragged = follow(r, &old, length);
            if self.dragged.is_none() {
                self.drop_caret = None
            }
        }
        self.pending = self.pending.take().and_then(|mut p| {
            let next = follow(p.range.clone(), &old, length)?;
            p.index = if next.start >= p.range.start {
                p.index.saturating_add(next.start - p.range.start)
            } else {
                p.index.saturating_sub(p.range.start - next.start)
            };
            p.range = next;
            Some(p)
        });
    }
    pub fn finish(&mut self, moved_away: bool, length: usize) -> Option<Range<usize>> {
        removed(self.dragged.take(), moved_away, length)
    }
    pub fn action(&mut self, index: usize, offer: Offer, same: bool) -> Action {
        if same && (self.dragged.is_none() || inside(index, self.dragged.as_ref())) {
            self.drop_caret = None;
            return Action::None;
        }
        self.drop_caret = Some(index);
        offer.action(same)
    }
    pub fn perform<H: DropHost>(
        &mut self,
        action: Action,
        index: usize,
        same: bool,
        host: &mut H,
    ) -> bool {
        self.drop_caret = None;
        if action == Action::None {
            return false;
        }
        host.unmark();
        let source = if same {
            let Some(range) = self.dragged.as_ref().filter(|r| r.end <= host.length()) else {
                return false;
            };
            Some(range.clone())
        } else {
            None
        };
        let Some((text, length)) = host.content(source.clone()) else {
            return false;
        };
        if same {
            self.dragged = None
        }
        let mut at = index;
        if let Some(range) = removed(source, action == Action::Move, host.length()) {
            host.group(true);
            let mut success = host.replace(range.clone(), None, true);
            if success {
                at = after_removal(at, &range);
                success = host.replace(at..at, Some(&text), true);
                if !success {
                    host.replace(range.start..range.start, Some(&text), false);
                    host.select(range, false);
                }
            }
            host.group(false);
            if !success {
                return false;
            }
        } else if !host.replace(at..at, Some(&text), true) {
            return false;
        }
        host.select(at..at.saturating_add(length), true);
        host.focus();
        true
    }
}
pub trait DropHost {
    type Content;
    fn unmark(&mut self);
    fn length(&self) -> usize;
    fn content(&mut self, source: Option<Range<usize>>) -> Option<(Self::Content, usize)>;
    fn group(&mut self, begin: bool);
    fn replace(
        &mut self,
        range: Range<usize>,
        content: Option<&Self::Content>,
        check: bool,
    ) -> bool;
    fn select(&mut self, range: Range<usize>, user: bool);
    fn focus(&mut self);
}

#[cfg(test)]
#[path = "text_drop_tests.rs"]
mod tests;
