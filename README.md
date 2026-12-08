# The Pythagorean theorem in Lean 4, proved from scratch

A complete, machine-checked proof of the Pythagorean theorem for right triangles
with integer coordinates, written in Lean 4 **without Mathlib**, and written so
that a reader who knows high-school geometry but has never seen Lean can follow
every step.

| | |
|---|---|
| Proof file | [`Pythagoras.lean`](Pythagoras.lean) |
| Axiom report | [`CheckAxioms.lean`](CheckAxioms.lean) |
| Lean version | 4.19.0, commit `6caaee842e94` (Release) |
| Mathlib version | not used. The file imports only `Init`, Lean's built-in prelude |
| Command to check it | `lake build` |
| Build time | about 3 seconds from a clean checkout |

## Verified output

A clean run of the checker, with the build directory deleted first:

```
$ rm -rf .lake
$ lake build
info: pythagoras: no previous manifest, creating one from scratch
info: toolchain not updated; already up-to-date
✔ [2/3] Built Pythagoras
Build completed successfully.
exit=0
```

The axiom report, which is how you see that nothing was left unfinished and no
extra assumptions were smuggled in:

```
$ lake env lean CheckAxioms.lean
'Pythagoras.pythagoras' depends on axioms: [propext, Quot.sound]
'Pythagoras.pythagoras_coords' depends on axioms: [propext, Quot.sound]
'Pythagoras.converse' depends on axioms: [propext, Quot.sound]
...
```

`propext` and `Quot.sound` are two axioms that ship with Lean's kernel and that
its standard tactics use. They are not assumptions added by this proof. Section
6 explains exactly what they are and why they appear.

## Quick start

This project lives on the branch `pythagoras-lean4` of the repository
`erhou11/952121-tools`. Clone only that branch:

```bash
# 1. Install the Lean toolchain manager once (if you do not have it):
#    curl https://elan.lean-lang.org/elan-init.sh -sSf | sh
# 2. Then:
git clone -b pythagoras-lean4 https://github.com/erhou11/952121-tools.git pythagoras-lean4
cd pythagoras-lean4
lake build
lake env lean CheckAxioms.lean
```

`lean-toolchain` pins Lean 4.19.0, so `elan` downloads exactly that version on
the first build. Nothing else is needed: no Mathlib, no cache, no network after
the toolchain is fetched.

## 1. The statement

Put the right angle at the origin `O = (0, 0)`. Let the two legs end at points
`A = (a, b)` and `B = (c, d)`. The legs are perpendicular, and for integer
coordinates that is the single equation

```
a * c + b * d = 0
```

which is the dot product of the two leg vectors. The hypotenuse is the segment
from `B` to `A`, whose vector is `(a - c, b - d)`. The theorem claims

```
(a - c) * (a - c) + (b - d) * (b - d) = (a * a + b * b) + (c * c + d * d)
```

In words: the square on the hypotenuse equals the two squares on the legs.

In Lean the same statement is reached through small definitions, so that the
proof can talk about vectors instead of loose coordinates:

```lean
abbrev Vec : Type := Int × Int

def add (u v : Vec) : Vec := (u.1 + v.1, u.2 + v.2)
def sub (u v : Vec) : Vec := (u.1 - v.1, u.2 - v.2)
def dot (u v : Vec) : Int := u.1 * v.1 + u.2 * v.2
def lenSq (u : Vec) : Int := dot u u
```

`u.1` and `u.2` are the two coordinates of the vector `u`. `lenSq u` is the
squared length of `u`, which avoids square roots entirely. The main theorem is
then one line to state:

```lean
theorem pythagoras (u v : Vec) (h : dot u v = 0) : lenSq (sub u v) = lenSq u + lenSq v
```

Read it as: for any two vectors `u` and `v`, if they are perpendicular (`h`),
then the squared length of their difference (the hypotenuse) is the sum of their
squared lengths (the legs).

## 2. The proof for a human, step by step

This is the whole idea of the proof. Nothing below uses any fact beyond
expanding brackets and the given equation `a*c + b*d = 0`.

### Step 0: fix the picture

The right angle is at the origin, the legs are `(a, b)` and `(c, d)`, the
hypotenuse is `(a - c, b - d)`. Two vectors are perpendicular exactly when their
dot product is zero, which is the hypothesis `h`.

### Step 1: expand the square of a difference

High-school algebra gives

```
(a - c)^2 = a^2 - 2ac + c^2
```

Lean's version of this line is

```lean
theorem sq_sub (a b : Int) :
    (a - b) * (a - b) = a * a - (a * b + b * a) + b * b
```

It says the same thing, written as `a*b + b*a` instead of `2*a*b`. That looks
like a pointless difference, but it is the key to the elegance of the proof: the
two cross terms are kept as a *symmetric pair*, and pairs like that can be
matched directly against the hypothesis, with no factor 2 to divide by later.
The same lemma, applied to the second coordinate, gives

```
(b - d)^2 = b^2 - (bd + db) + d^2
```

### Step 2: add the two coordinates

Add the two expansions:

```
(a-c)^2 + (b-d)^2 = (a^2 + b^2) + (c^2 + d^2) - [ (ac + ca) + (bd + db) ]
```

The bracket is the only piece that stands between us and the claim. Everything
else is already the right-hand side.

### Step 3: the bracket is zero, because the angle is a right angle

The hypothesis says `ac + bd = 0`. Because multiplication of integers commutes,
`ca = ac` and `db = bd`, so the bracket equals

```
(ac + bd) + (ca + db) = (ac + bd) + (ac + bd) = 0 + 0 = 0
```

This is the step where geometry enters. The right angle does not add a new
picture, it makes one algebraic expression vanish. In Lean this is

```lean
theorem cross_terms_vanish (u v : Vec) (h : dot u v = 0) : dot u v + dot v u = 0
```

### Step 4: subtract zero

```
(a-c)^2 + (b-d)^2 = (a^2 + b^2) + (c^2 + d^2) - 0 = a^2 + b^2 + c^2 + d^2
```

which is the Pythagorean identity. Steps 2 to 4 are packaged in Lean as one
lemma, the law of cosines for squared lengths:

```lean
theorem lenSq_sub (u v : Vec) :
    lenSq (sub u v) = lenSq u + lenSq v - (dot u v + dot v u)
```

and the final assembly is a three line `calc` chain:

```lean
theorem pythagoras (u v : Vec) (h : dot u v = 0) : lenSq (sub u v) = lenSq u + lenSq v := by
  calc
    lenSq (sub u v) = lenSq u + lenSq v - (dot u v + dot v u) := lenSq_sub u v
    _ = lenSq u + lenSq v - 0 := by rw [cross_terms_vanish u v h]
    _ = lenSq u + lenSq v := by rw [Int.sub_zero]
```

Read a `calc` block as a chain of equalities in a school exercise. The first
line says: the left side equals the expression with the cross terms. The second
line says: and that equals itself with the cross terms replaced by zero, using
`cross_terms_vanish`. The third says: subtracting zero changes nothing. `_`
means "the right side of the line above". `by rw [h]` means "prove this step by
rewriting with the equality `h`".

### Step 5, a bonus: the converse

The same lemmas also give the converse, so the identity is exactly equivalent to
perpendicularity: if `|u - v|^2 = |u|^2 + |v|^2` then `dot u v = 0`. The only
extra work is that the two cross terms are equal to each other, so their sum is
twice `dot u v`, and an integer whose double is zero is zero.

## 3. The map from mathematics to Lean

| Mathematical step | Lean name | What it states |
|---|---|---|
| Expand `(a+b)^2` | `sq_add` | `(a+b)*(a+b) = a*a + (a*b + b*a) + b*b` |
| Expand `(a-b)^2` | `sq_sub` | `(a-b)*(a-b) = a*a - (a*b + b*a) + b*b` |
| Dot product is symmetric | `dot_comm` | `dot u v = dot v u` |
| Dot product is additive | `dot_add` | `dot (u+v) w = dot u w + dot v w` |
| Expand the squared hypotenuse | `lenSq_sub` | `lenSq (sub u v) = lenSq u + lenSq v - (dot u v + dot v u)` |
| Expand the squared sum | `lenSq_add` | `lenSq (add u v) = lenSq u + lenSq v + (dot u v + dot v u)` |
| Perpendicular means the cross terms die | `cross_terms_vanish` | `dot u v = 0` implies `dot u v + dot v u = 0` |
| The theorem | `pythagoras` | `lenSq (sub u v) = lenSq u + lenSq v` |
| The same, for a sum | `pythagoras_add` | `lenSq (add u v) = lenSq u + lenSq v` |
| The same, in bare coordinates | `pythagoras_coords` | the four-variable identity of Section 1 |
| The converse | `converse` | the identity implies `dot u v = 0` |

Each of these is a real proof, not a restatement of a library theorem: there is
no Mathlib in the project, so `sq_add` and `sq_sub` are proved by multiplying
out brackets with `rw [Int.add_mul, Int.mul_add]`, and the vector lemmas are
proved by reducing to coordinates and comparing sums of products.

Two small remarks about the proof style, which are worth knowing because they
show how little the proof assumes. First, it never divides, so it is valid over
the integers, and the same text works over the rationals and the reals. Second,
it only uses associativity, commutativity and distributivity, so it is valid in
any commutative ring, not just in numbers.

## 4. How Lean works, for a beginner

### 4.1 What a proof assistant is

A proof assistant is a program that checks proofs. You write mathematics in a
formal language, the program verifies it line by line, and if it accepts your
file you know the statement is true, not because a reviewer was convinced, but
because a small trusted program examined every step. Lean 4 is one of the two
main proof assistants in use today for mathematics, together with Coq/Rocq.

Lean is also a programming language, and the two roles share one syntax. That is
why the file opens with `def` declarations that look like code and continues
with `theorem` declarations that look like mathematics.

### 4.2 Propositions are types, proofs are values

This is the single most important idea, and it is not as strange as it sounds.
In Lean every statement is a *type*, and a proof of the statement is a *value*
of that type. The statement `1 + 1 = 2` is a type; the proof is a value of it.
The statement `dot u v = 0` is a type; the hypothesis `h` in `pythagoras` is a
value of it.

So `theorem pythagoras (u v : Vec) (h : dot u v = 0) : lenSq (sub u v) = lenSq u + lenSq v`
is a function in that sense. It takes two vectors and a proof that they are
perpendicular, and returns a proof of the identity. If you leave the proof body
out and ask Lean what is missing, it prints the *goal*, the type you still have
to inhabit:

```
⊢ lenSq (sub u v) = lenSq u + lenSq v
```

Everything in the proof is about producing a value of that goal type.

### 4.3 Tactics build the proof for you

Writing proof values by hand is painful, so Lean offers *tactics*: commands that
transform the goal step by step until nothing is left. The ones used here are
the beginner's standard set:

| Tactic | What it does |
|---|---|
| `rw [h]` | replace the left side of the equation `h` by its right side, everywhere it occurs |
| `simp only [a, b]` | unfold the listed definitions and rewrite with the listed lemmas, nothing else |
| `ac_rfl` | prove a goal that is true by associativity and commutativity alone |
| `omega` | decide a goal of linear integer arithmetic, treating products like `a*a` as single unknowns |
| `calc` | write a proof as a chain of equalities, one per line |
| `decide` | compute a closed statement, used for the concrete 3-4-5 example |
| `have` | state and prove an intermediate fact, then use it |

A reader can check the tactics' meaning by their names in the table of Section 3:
the whole file is `rw` and `simp only` to expand, `ac_rfl` to collect equal
terms, `omega` to finish linear arithmetic, and `calc` to present the argument in
the order a human would write it.

### 4.4 The kernel

Tactics are clever, complicated programs, and a bug in a tactic must never be
able to prove something false. Lean is built so that it cannot: when a tactic
script runs, it produces an ordinary proof term, and that term is then checked by
the *kernel*, a tiny program of a few thousand lines that knows only the basic
rules of the logic. If the kernel accepts the term, the theorem is true, whatever
the tactics did on the way. This design, where the trusted core is small and
everything else is untrusted, is why proof assistants can be trusted with
important mathematics.

Two consequences matter for reading this repository. The kernel also tells you
what a proof *assumed*, through `#print axioms`, which is the command used in
`CheckAxioms.lean`. And a placeholder called `sorry` lets you skip a proof while
Lean warns you, which is why a serious submission must be checked for it.

### 4.5 Lean core, Std, and Mathlib

Lean ships with a small standard library, the `Init` and `Std` modules, which
contain the integers, lists, basic tactics and so on. This project imports only
`Init`. On top of that sits Mathlib, the community library of formalized
mathematics: hundreds of contributors, well over a million lines, covering
algebra, analysis, topology, number theory, and much more. Mathlib is where a
Lean mathematician finds theorems such as the intermediate value theorem or the
classification of finite simple groups.

Using Mathlib here was possible but undesirable. Mathlib already contains
squared-norm lemmas, and dressing one of them up as the Pythagorean theorem
would prove nothing about the geometry. The point of this repository is to show
the actual expansion and cancellation, so the project stays on the bare prelude
and proves every step itself.

### 4.6 The toolchain: elan, lake, lean-toolchain

Three names appear in the commands above.

`lean-toolchain` is a one line file that names the exact Lean version, so that
everyone who builds this project uses the same one. `elan` is the toolchain
manager that reads that file and fetches the right compiler. `lake` is the build
tool, the Lean equivalent of `cargo` or `make`: `lake build` compiles every file
of the library and reports errors with their exact position.

## 5. Where Lean is used beyond this small proof

Lean began as a research project by Leonardo de Moura at Microsoft Research and
is now used far outside pure mathematics. A few real examples:

* **Formalizing research mathematics.** In 2021 Peter Scholze challenged the
  formalization community to check his work on condensed mathematics; the
  Liquid Tensor Experiment finished the main theorem in Lean in 2022. Earlier,
  a master's project had formalized the existence of a sphere eversion. A large
  ongoing project led by Kevin Buzzard aims at Fermat's Last Theorem.
* **Verifying software and hardware.** Proof assistants are used to check
  compilers, operating system components, distributed protocols and processor
  designs, where a bug is expensive and testing cannot cover every case. Lean's
  own kernel has been re-implemented and verified inside Lean itself.
* **Cryptography.** The mathematics behind zero-knowledge proofs and signature
  schemes is delicate, and getting it wrong has cost real money. Teams working
  on such systems use Lean to check the algebraic identities and the security
  arguments, which are exactly the kind of bracket expansions that this
  repository performs, only larger.
* **AI theorem proving.** In 2024 DeepMind's AlphaProof reached silver medal
  level at the International Mathematical Olympiad, and it works by searching
  for Lean proofs and having them verified. Lean is the substrate for a growing
  family of machine learning systems, and public benchmarks of olympiad and
  university problems are written as Lean statements.
* **Teaching.** The Natural Number Game and the Xena project at Imperial College
  London teach undergraduate mathematics by having students prove it in Lean,
  which turns "do you follow the argument?" into something a machine can answer.

## 6. Honest details

**Why integers.** Integers keep the file free of Mathlib, and the theorem is
about the algebra, not about the number system: no step divides, so replacing
`Int` by the rationals or the reals changes nothing in the proof. The geometric
content is the same as for real coordinates, and the concrete example at the end
of the file checks the 3-4-5 triangle by computation.

**What the axiom report means.** `#print axioms` lists the axioms a proof term
uses. Lean's kernel has three built-in axioms: `propext` (two propositions that
imply each other are equal), `Quot.sound` (quotients identify equivalent
elements), and `Classical.choice`. The proofs here use the first two because the
standard tactics `omega`, `simp` and `ac_rfl` use them internally. This project
declares no axiom of its own, and it uses no `Classical.choice`, so nothing
beyond Lean's own foundations is assumed.

**No unfinished proofs.** There is no placeholder anywhere in `Pythagoras.lean`.
You can check that with a word search over the file; the only occurrence of the
word in the repository is in this README and in the docstring of
`CheckAxioms.lean`, which explains what the axiom report guards against.

**Reproducing the exact check.** `lake build` on a clean checkout, with the
pinned toolchain from `lean-toolchain`, produces the output shown at the top.

## Repository layout

```
Pythagoras.lean      the proof, with comments for a human reader
CheckAxioms.lean     prints the axioms each theorem depends on
lakefile.toml        the Lake package definition
lean-toolchain       Lean 4.19.0
lake-manifest.json   written by Lake, no dependencies
build.log            the captured output of a clean lake build
.gitignore           keeps the .lake build directory out of git
```
