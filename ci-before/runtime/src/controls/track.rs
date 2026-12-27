use super::{swift_max, swift_min};
use loom_motion::GlideSamples;

pub const GLIDE_PIN_HOLD_DURATION: f64 = 3600.;
pub const COUNTER_KEY_PRUNE_THRESHOLD: usize = 32;

pub fn reveal_displacement(from: f64, target: f64, scale: f64) -> f64 {
    let scale = swift_max(1., scale);
    (from * scale).round() / scale - (-target * scale).round() / scale
}

pub fn pin_track(
    samples: &mut GlideSamples,
    from: f64,
    begin: f64,
    end: f64,
    mut progress: impl FnMut(f64) -> f64,
) {
    let span = end - begin;
    let steps = if span.is_finite() && span > 0. {
        (span * 120.).ceil().clamp(1., 12_000.) as usize
    } else {
        1
    };
    samples.times.clear();
    samples.offsets.clear();
    samples.times.reserve(steps + 1);
    samples.offsets.reserve(steps + 1);
    for i in 0..=steps {
        let time = begin + span * i as f64 / steps as f64;
        samples.times.push(time);
        samples.offsets.push(-from * (1. - progress(time - begin)));
    }
}

#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct TrackingBlend {
    pub from: f64,
    pub begin: f64,
    pub duration: f64,
}

impl TrackingBlend {
    pub fn remaining(self, now: f64) -> f64 {
        if self.duration > 0. {
            self.from * (1. - swift_min(swift_max((now - self.begin) / self.duration, 0.), 1.))
        } else {
            0.
        }
    }

    pub fn restart(&mut self, moved: f64, begin: f64, duration: f64) {
        self.from = moved + self.remaining(begin);
        self.begin = begin;
        self.duration = duration;
    }
}

#[derive(Clone, Copy, Debug)]
pub struct GlideTrack<'a> {
    pub samples: &'a GlideSamples,
    pub position: f64,
    pub translation: f64,
}

impl GlideTrack<'_> {
    pub fn offset(self, time: f64) -> f64 {
        let samples = self.samples;
        let count = samples.times.len().min(samples.offsets.len());
        if count == 0 {
            return -self.position;
        }
        let index = if time < samples.times[0] {
            0
        } else if time >= samples.times[count - 1] {
            count - 1
        } else {
            samples.times[..count]
                .partition_point(|&t| t <= time)
                .saturating_sub(1)
        };
        self.translation + samples.offsets[index]
    }

    pub fn residual(self, time: f64, lead: f64) -> f64 {
        lead - self.offset(time) - self.position
    }

    pub fn keyframes(self, frames: &mut GlideSamples, hold: f64) -> Option<f64> {
        frames.times.clear();
        frames.offsets.clear();
        let times = &self.samples.times;
        let first = *times.first()?;
        let span = swift_max(times.last()? - first, 0.) + hold;
        frames.times.reserve(times.len() + 1);
        frames
            .times
            .extend(times.iter().map(|t| (t - first) / span));
        frames.times.push(1.);
        frames
            .offsets
            .extend(self.samples.offsets.iter().map(|x| -x - self.position));
        Some(span)
    }
}
