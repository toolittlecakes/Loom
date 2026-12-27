use crate::{
    binary::Constants,
    model::Value,
    values::{Arena, Error, Result},
};

pub(crate) type BuiltinFn = fn(&Constants<'_>, &mut Arena, u8, &[Value]) -> Result<Value>;

pub(crate) const FUNCTIONS: [BuiltinFn; 113] = [crate::builtins::call; 113];

pub(crate) fn call(
    constants: &Constants<'_>,
    arena: &mut Arena,
    op: u8,
    args: &[Value],
) -> Result<Value> {
    match FUNCTIONS.get(op as usize).ok_or(Error::Builtin(op))?(constants, arena, op, args) {
        Err(Error::Unsupported(_)) if crate::text_facts::supported(op) => {
            let mut remaining = crate::values::STATE_BYTES;
            let reply = crate::text_facts::reply(
                crate::values::Values { constants, arena },
                op,
                args,
                &mut remaining,
            )?;
            crate::builtins::batch::finish(
                constants,
                arena,
                crate::builtins::batch::Request {
                    opcode: op,
                    arguments: args,
                },
                reply,
            )
        }
        result => result,
    }
}
