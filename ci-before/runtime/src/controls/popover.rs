use super::{Point, hit::HitNode, swift_max, swift_min};
use crate::{
    model::{Frame, Value},
    session::{Event, Input, Session},
    values::{Error, Result},
};

pub const DEFAULT_RADIUS: f64 = 10.;

pub fn valid_source(source_window: Option<u64>, window: Option<u64>) -> bool {
    source_window.is_some() && source_window == window
}

pub fn clipped_anchor(rect: Frame, bounds: Frame) -> Option<Frame> {
    let x = swift_max(rect.x, bounds.x);
    let y = swift_max(rect.y, bounds.y);
    let width = swift_min(rect.x + rect.width, bounds.x + bounds.width) - x;
    let height = swift_min(rect.y + rect.height, bounds.y + bounds.height) - y;
    (width > 0. && height > 0.).then_some(Frame {
        x,
        y,
        width,
        height,
    })
}

pub fn visible_anchor(
    nodes: &[HitNode],
    target: u32,
    visible: Frame,
    mut rendered: impl FnMut(u32) -> Frame,
) -> Option<Frame> {
    let node = nodes.get(target as usize)?;
    if node.hidden {
        return None;
    }
    let mut rect = clipped_anchor(rendered(target), visible)?;
    let mut next = node.parent;
    for _ in 0..nodes.len() {
        let Some(id) = next else { return Some(rect) };
        let parent = nodes.get(id as usize)?;
        if parent.hidden {
            return None;
        }
        if parent.scroll_offset.is_some() || (!parent.escapes_frame && !parent.transparent) {
            rect = clipped_anchor(rect, rendered(id))?;
        }
        next = parent.parent;
    }
    None
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Edge {
    Above,
    Below,
    Left,
    Right,
}

impl Edge {
    pub fn name(self) -> &'static str {
        match self {
            Self::Above => "above",
            Self::Below => "below",
            Self::Left => "left",
            Self::Right => "right",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Placement {
    pub body: Frame,
    pub arrow: Frame,
    pub side: Edge,
}
impl Placement {
    pub fn arrow_origin(self) -> Point {
        Point {
            x: self.arrow.x - self.body.x,
            y: self.arrow.y - self.body.y,
        }
    }

    pub fn in_session(
        session: &mut Session<'_>,
        size: Point,
        anchor: Frame,
        bounds: Point,
        edge: Edge,
        arrow: bool,
        corner_radius: f64,
    ) -> Result<Option<Self>> {
        Self::resolve(
            size,
            anchor,
            bounds,
            edge,
            arrow,
            corner_radius,
            |handler, args| {
                session.step(&[Event::Handler(handler, args)])?;
                Self::read(session)
            },
        )
    }

    fn read(session: &Session<'_>) -> Result<Self> {
        let values = session.values();
        let index = session
            .document()
            .slots
            .iter()
            .position(|slot| values.string(slot.name) == Ok("plan"))
            .ok_or(Error::InvalidReference)?;
        let Some(&Value::Record(id)) = session.state().get(index) else {
            return Err(Error::InvalidReference);
        };
        let (keys, items) = values.record(id)?;
        let get = |name: &str| -> Result<Value> {
            for (&key, &value) in keys.iter().zip(items) {
                if values.string(key)? == name {
                    return Ok(value);
                }
            }
            Err(Error::InvalidReference)
        };
        let frame = |name: &str| -> Result<Frame> {
            let Value::List(range) = get(name)? else {
                return Err(Error::InvalidReference);
            };
            let &[x, y, width, height] = values.list(range)? else {
                return Err(Error::InvalidReference);
            };
            let number = |v| values.double(v).ok_or(Error::InvalidReference);
            Ok(Frame {
                x: number(x)?,
                y: number(y)?,
                width: number(width)?,
                height: number(height)?,
            })
        };
        let Value::String(edge) = get("edge")? else {
            return Err(Error::InvalidReference);
        };
        let side = match values.string(edge)? {
            "above" => Edge::Above,
            "below" => Edge::Below,
            "left" => Edge::Left,
            "right" => Edge::Right,
            _ => return Err(Error::InvalidReference),
        };
        Ok(Self {
            body: frame("body")?,
            arrow: frame("arrow")?,
            side,
        })
    }

    fn resolve(
        size: Point,
        anchor: Frame,
        bounds: Point,
        edge: Edge,
        arrow: bool,
        corner_radius: f64,
        evaluate: impl FnOnce(&str, &[Input<'_>]) -> Result<Self>,
    ) -> Result<Option<Self>> {
        use Input::{Double, Int, Text};
        if !(anchor.width > 0. && anchor.height > 0.) {
            return Ok(None);
        }
        let plan = evaluate(
            "popover",
            &[
                Double(bounds.x),
                Double(bounds.y),
                Double(size.x),
                Double(size.y),
                Double(anchor.x),
                Double(anchor.y),
                Double(anchor.width),
                Double(anchor.height),
                Text(edge.name()),
                Int(if arrow { 8 } else { 0 }),
                Double(corner_radius),
            ],
        )?;
        Ok((plan.body.width >= 2. && plan.body.height >= 2.).then_some(plan))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::controls::menu::can_present_popover;
    fn rect(x: f64, y: f64, width: f64, height: f64) -> Frame {
        Frame {
            x,
            y,
            width,
            height,
        }
    }
    #[test]
    fn presentation_and_anchor_guards() {
        assert!(can_present_popover(true, false, false, true, 120., 80.));
        assert!(!can_present_popover(false, false, false, true, 120., 80.));
        assert!(!can_present_popover(true, true, false, true, 120., 80.));
        assert!(!can_present_popover(true, false, false, true, 0., 80.));
        assert!(valid_source(Some(1), Some(1)));
        assert!(!valid_source(Some(1), Some(2)));
        assert!(!valid_source(None, None));
        assert_eq!(
            clipped_anchor(rect(-10., 10., 50., 40.), rect(0., 0., 100., 100.)),
            Some(rect(0., 10., 40., 40.))
        );
    }

    #[test]
    fn only_part_inside_every_clipping_parent_counts() {
        let mut nodes = [HitNode::default(); 5];
        for (i, n) in nodes.iter_mut().enumerate() {
            n.parent = i.checked_sub(1).map(|p| p as u32);
        }
        nodes[0].escapes_frame = true;
        nodes[1].scroll_offset = Some(Point::default());
        nodes[2].transparent = true;
        let visible = rect(0., 0., 200., 200.);
        let mut frames = [
            rect(0., 0., 30., 30.),
            rect(20., 0., 90., 40.),
            Frame::default(),
            rect(0., 0., 50., 90.),
            rect(10., 10., 60., 60.),
        ];
        let anchor =
            |n: &[HitNode], v: Frame, f: &[Frame]| visible_anchor(n, 4, v, |i| f[i as usize]);
        assert_eq!(
            anchor(&nodes, visible, &frames),
            Some(rect(20., 10., 30., 30.))
        );
        assert_eq!(
            anchor(&nodes, rect(0., 0., 25., 15.), &frames),
            Some(rect(20., 10., 5., 5.))
        );
        frames[3].width = 20.;
        assert_eq!(anchor(&nodes, visible, &frames), None);
        frames[3].width = 50.;
        for i in [4, 1] {
            nodes[i].hidden = true;
            assert_eq!(anchor(&nodes, visible, &frames), None);
            nodes[i].hidden = false;
            assert!(anchor(&nodes, visible, &frames).is_some());
        }
    }

    #[test]
    fn plan_receives_anchor_and_arrow_depth_and_rejects_missing_room() {
        let size = Point { x: 112., y: 80. };
        let window = Point { x: 320., y: 240. };
        assert_eq!(
            Placement::resolve(
                size,
                rect(10., 10., 0., 20.),
                window,
                Edge::Below,
                true,
                10.,
                |_, _| panic!()
            )
            .unwrap(),
            None
        );
        let anchor = rect(10., 200., 20., 20.);
        for arrow in [false, true] {
            let plan=Placement::resolve(size,anchor,window,Edge::Below,arrow,10.,|handler,args|{
                assert_eq!(handler,"popover");
                assert!(matches!(args,[Input::Double(320.),Input::Double(240.),Input::Double(112.),Input::Double(80.),Input::Double(10.),Input::Double(200.),Input::Double(20.),Input::Double(20.),Input::Text("below"),Input::Int(depth),Input::Double(10.)] if *depth==if arrow{8}else{0}));
                Ok(Placement{body:rect(0.,112.,112.,80.),arrow:rect(12.,192.,16.,8.),side:Edge::Above})
            }).unwrap().unwrap();
            assert_eq!(plan.arrow_origin(), Point { x: 12., y: 80. });
        }
        for (width, height) in [(1., 80.), (112., 0.)] {
            assert!(
                Placement::resolve(size, anchor, window, Edge::Below, true, 10., |_, _| Ok(
                    Placement {
                        body: rect(0., 0., width, height),
                        arrow: Frame::default(),
                        side: Edge::Below
                    }
                ))
                .unwrap()
                .is_none()
            );
        }
    }
}
