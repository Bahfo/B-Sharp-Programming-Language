# Feature Specification: `public` / `private` members

Status: Implemented
Owner approval: 2026-12-20, in conversation: "I made a decision to make
private and public only inside containers and structs. Nothing more." then
"Approved. Make private and public for containers, blocks, and structs. I
started working on it inside parser. Complete it."
Struct meaning: structs have no methods, so "private to the struct" would
make a field unusable; the implemented meaning is private to the file that
defines the struct (option 2 of the options presented).
Not part of this change: file-level `public`/`private`, `global`, `local`.

## Syntax

```
container Bank {
    private {                     // block form
        var balance = 0
        fn log(msg) { ... }
    }
    public fn get() { return self.balance }   // single-member form
    fn deposit(n) { ... }         // no keyword: public (unchanged default)
}

struct Account {
    var owner = ""
    private var pin = 1234
}
```

- Allowed only directly in a container or struct body (SYN109 elsewhere:
  file level, functions, methods, `if`/loop bodies).
- Not nested (SYN110). The member(s) must be declarations (SYN111).
- Container members: `var`, `const`, `fn`, `struct`, nested `container`.
- Struct members: fields only (`var`/`const`), as before (SYN073).
- The block is not a scope: members are defined in the body as before.
- `public` and `private` are keywords (no longer usable as names).

## Old versus new behavior

| | Before | Now |
|---|---|---|
| Container member visibility | every member reachable via `C::m` | unmarked and `public` members as before; `private` members only from the container's own code |
| Struct field visibility | every field reachable via `p.f` and the constructor | unmarked/`public` as before; `private` fields only in the struct's file |
| `var public = 1` | allowed | syntax error (keyword) |

## Rules

Containers (RUN157 "'m' is private to container C"):
- Allowed: the container's methods, its init code, containers nested in it
  (they see their parents' privates).
- Refused: any other code, in the same file or not, including the parent of
  a container trying to reach its nested container's privates.
- Covers read, write and call (`_resolve_container_path`), and private
  nested containers on a path (`C::Hidden::x`). `self.m` is never checked:
  `self` only exists in the container's own methods.

Structs (RUN158 "Field 'f' of struct S is private to <file>"):
- Allowed: any code in the file that defines the struct, including its
  functions called from other files.
- Refused elsewhere: `p.f`, `p.f = v`, `S(f = v)`, and a positional
  constructor argument that lands on a private field.
- Printing, `__to_String` and equality still include private fields.

## Implementation

- `tokens.KEYWORDS`: `public`, `private`.
- Parser: `_body_types` stack ("container", "struct", "block",
  "visibility"); `visibility_member()` builds `VisibilityBlockNode`.
- Containers: `visit_ContainerDefNode` unpacks blocks
  (`_flatten_visibility`) and stores `entry["visibility"]` /
  `ContainerScope.visibility`; `_resolve_container_path` checks with
  `_inside_container` (walks `_self_stack[-1]` up `parent_scope`).
- Structs: `visit_VisibilityBlockNode` marks the fields; instances carry
  `definition_file`; checks in `visit_PropertyAccessNode`,
  `visit_PropertyAssignNode` and `StructDefinition._bind_fields`.

## Acceptance tests

`Tests/unit/runtime/test_visibility.py` (feature `RUN.visibility`).
