use super::{swift_max, swift_min};

#[derive(Clone, Copy, Debug)]
pub struct ScrollPosition {
    pub value: f64,
    pub furthest: f64,
    pub viewport: f64,
    pub page_length: f64,
    pub horizontal: bool,
    pub sticks_to_bottom: bool,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PageDirection {
    Left,
    Right,
    Up,
    Down,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct CaughtScroll {
    pub offset: f64,
    pub overshoot: Option<f64>,
}

impl ScrollPosition {
    pub fn caught(self, residual: f64) -> CaughtScroll {
        let shown = self.value + residual;
        let offset = self.clamp(shown);
        CaughtScroll {
            offset,
            overshoot: ((shown - offset).abs() > 0.01).then_some(offset - shown),
        }
    }

    pub fn settle(&mut self, offset: f64) {
        self.value = offset;
        if !self.horizontal {
            self.sticks_to_bottom = offset >= self.furthest - 0.5;
        }
    }

    pub fn page_step(viewport: f64, insets: [f64; 2]) -> f64 {
        swift_max(1., viewport - insets[0] - insets[1] - 24.)
    }

    pub fn turning(self, direction: PageDirection, from: Option<f64>) -> Option<f64> {
        use PageDirection::*;
        if matches!(direction, Left | Right) != self.horizontal {
            return None;
        }
        let step = if matches!(direction, Left | Up) {
            -self.page_length
        } else {
            self.page_length
        };
        Some(from.unwrap_or(self.value) + step)
    }

    pub fn clamp(self, value: f64) -> f64 {
        swift_min(self.furthest, swift_max(0., value))
    }

    pub fn move_by(&mut self, distance: f64) -> bool {
        let value = self.clamp(self.value + distance);
        if self.value == value {
            return false;
        }
        self.settle(value);
        true
    }

    pub fn at_percent(self, percent: f64) -> f64 {
        if percent.is_finite() {
            self.furthest * (swift_min(100., swift_max(0., percent)) / 100.)
        } else {
            self.value
        }
    }

    pub fn scrolled_percent(self) -> f64 {
        let fraction = if self.furthest > 0. {
            self.value / self.furthest
        } else {
            0.
        };
        swift_min(100., swift_max(0., (fraction * 100.).round()))
    }

    pub fn page_percent(self) -> f64 {
        if self.furthest > 0. {
            swift_min(100., (self.page_length / self.furthest) * 100.)
        } else {
            100.
        }
    }
}

#[derive(Clone, Copy, Debug)]
pub struct Scroller {
    pub start: f64,
    pub track: f64,
    pub visible: f64,
    pub content: f64,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum ScrollerPress {
    Holds { grab: f64, moves: bool },
    Pages(f64),
}

impl Scroller {
    pub fn needed(self) -> bool {
        self.content > self.visible + 1.
    }
    pub fn length(self, offset: f64) -> f64 {
        let full = swift_min(
            self.track,
            swift_max(24., self.track * self.visible / self.content),
        );
        let past = swift_max(
            swift_max(0., -offset),
            offset - (self.content - self.visible),
        );
        swift_max(swift_min(full, 8.), full - past)
    }
    pub fn position(self, offset: f64, length: f64) -> f64 {
        self.start
            + (self.track - length)
                * swift_min(1., swift_max(0., offset / (self.content - self.visible)))
    }
    pub fn offset(self, point: f64, grab: f64, length: f64) -> f64 {
        swift_min(
            1.,
            swift_max(
                0.,
                (point - self.start - length * grab) / swift_max(1., self.track - length),
            ),
        ) * (self.content - self.visible)
    }
    pub fn press(point: f64, knob: f64, length: f64, jumps: bool, page: f64) -> ScrollerPress {
        if point >= knob && point <= knob + length {
            ScrollerPress::Holds {
                grab: (point - knob) / length,
                moves: false,
            }
        } else if jumps {
            ScrollerPress::Holds {
                grab: 0.5,
                moves: true,
            }
        } else {
            ScrollerPress::Pages(if point < knob { -page } else { page })
        }
    }
}

impl Scroller {
    pub const REACH: f64 = 12.;
    pub const WIDTH: f64 = 3.;
    pub const HOVER_WIDTH: f64 = 7.;
    pub const INSET: f64 = 2.;

    pub fn strength(age: f64, hold: f64, fade: f64) -> f64 {
        if fade > 0. {
            swift_max(0., swift_min(1., (hold + fade - age) / fade))
        } else {
            f64::from(age < hold)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn bar(track: f64, visible: f64, content: f64) -> Scroller {
        Scroller {
            start: 0.,
            track,
            visible,
            content,
        }
    }
    fn scroller() -> Scroller {
        Scroller {
            start: 10.,
            ..bar(200., 300., 1200.)
        }
    }
    #[test]
    fn visible_share_and_minimum_length() {
        for at in [0., 900.] {
            assert_eq!(scroller().length(at), 50.);
        }
        assert_eq!(bar(200., 200., 100_000.).length(0.), 24.);
        assert_eq!(bar(6., 200., 1000.).length(0.), 6.);
    }
    #[test]
    fn overscroll_squeezes() {
        for (at, expected) in [(-10., 40.), (915., 35.), (-500., 8.)] {
            assert_eq!(scroller().length(at), expected);
        }
        assert_eq!(bar(6., 200., 1000.).length(-500.), 6.);
    }
    #[test]
    fn stays_in_track() {
        for (at, expected) in [(-30., 10.), (450., 85.), (2000., 160.)] {
            assert_eq!(scroller().position(at, 50.), expected);
        }
    }
    #[test]
    fn drag_preserves_grab() {
        for (point, expected) in [(110., 450.), (0., 0.), (500., 900.)] {
            assert_eq!(scroller().offset(point, 0.5, 50.), expected);
        }
        assert_eq!(bar(24.5, 30., 90.).offset(0.5, 0., 24.), 30.);
    }
    #[test]
    fn press_pages_jumps_or_grabs() {
        use ScrollerPress::*;
        for (point, jumps, expected) in [
            (
                85.,
                false,
                Holds {
                    grab: 0.,
                    moves: false,
                },
            ),
            (
                95.,
                true,
                Holds {
                    grab: 0.2,
                    moves: false,
                },
            ),
            (
                135.,
                false,
                Holds {
                    grab: 1.,
                    moves: false,
                },
            ),
            (
                40.,
                true,
                Holds {
                    grab: 0.5,
                    moves: true,
                },
            ),
            (40., false, Pages(-276.)),
            (136., false, Pages(276.)),
        ] {
            assert_eq!(Scroller::press(point, 85., 50., jumps, 276.), expected);
        }
    }
    #[test]
    fn overflow_exceeds_one_point() {
        assert!(!bar(200., 200., 201.).needed());
        assert!(bar(200., 200., 202.).needed());
    }
    #[test]
    fn bar_sizes() {
        assert_eq!(
            [
                Scroller::REACH,
                Scroller::WIDTH,
                Scroller::HOVER_WIDTH,
                Scroller::INSET
            ],
            [12., 3., 7., 2.]
        );
    }
    #[test]
    fn bar_holds_and_fades() {
        for age in [0., 1.] {
            assert_eq!(Scroller::strength(age, 1., 0.3), 1.);
        }
        assert!((Scroller::strength(1.15, 1., 0.3) - 0.5).abs() <= 0.001);
        assert_eq!(Scroller::strength(2., 1., 0.3), 0.);
    }
}
