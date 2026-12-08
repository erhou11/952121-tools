import Init

/-!
# The Pythagorean theorem in the integer plane

A right triangle whose three vertices have integer coordinates satisfies

  (square of the hypotenuse) = (square of one leg) + (square of the other leg).

This file proves that statement from scratch: it uses no Mathlib, leaves no
subgoal unfinished, and declares no new axioms. The only library used is Lean's
built-in prelude.

Setup: a vector is a pair of integers. `dot u v` is the dot product and
`lenSq u` is the squared length. Two legs `u` and `v` are perpendicular when
`dot u v = 0`, and the hypotenuse that closes the triangle is `u - v`.
-/

namespace Pythagoras

/-- A vector of the plane with integer coordinates. -/
abbrev Vec : Type := Int × Int

/-- Vector addition. -/
def add (u v : Vec) : Vec := (u.1 + v.1, u.2 + v.2)

/-- The vector that goes from `v` to `u`, that is `u - v`. -/
def sub (u v : Vec) : Vec := (u.1 - v.1, u.2 - v.2)

/-- The dot product `u.1 * v.1 + u.2 * v.2`. -/
def dot (u v : Vec) : Int := u.1 * v.1 + u.2 * v.2

/-- The squared length of a vector, which is its dot product with itself. -/
def lenSq (u : Vec) : Int := dot u u

/-! ## Step 1: two identities about squares

These are the two algebraic identities the whole proof rests on. Each one is
proved by multiplying out the brackets and then collecting equal terms. -/

/-- `(a + b)^2 = a^2 + a*b + b*a + b^2`. -/
theorem sq_add (a b : Int) :
    (a + b) * (a + b) = a * a + (a * b + b * a) + b * b := by
  rw [Int.add_mul, Int.mul_add, Int.mul_add]
  ac_rfl

/-- `(a - b)^2 = a^2 - (a*b + b*a) + b^2`. -/
theorem sq_sub (a b : Int) :
    (a - b) * (a - b) = a * a - (a * b + b * a) + b * b := by
  rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
  omega

/-! ## Step 2: the dot product is symmetric and additive -/

/-- Symmetry: `dot u v = dot v u`. -/
theorem dot_comm (u v : Vec) : dot u v = dot v u := by
  simp only [dot]
  rw [Int.mul_comm u.1 v.1, Int.mul_comm u.2 v.2]

/-- Additivity in the first argument: `dot (u + v) w = dot u w + dot v w`. -/
theorem dot_add (u v w : Vec) : dot (add u v) w = dot u w + dot v w := by
  simp only [dot, add, Int.add_mul]
  ac_rfl

/-! ## Step 3: expanding the squared length of a sum and of a difference

Each side of the Pythagorean identity is expanded into squares plus cross
terms. The cross terms are the point of the whole proof: they are exactly what
the right angle kills. -/

/-- The cosine law: `|u - v|^2 = |u|^2 + |v|^2 - (dot u v + dot v u)`. -/
theorem lenSq_sub (u v : Vec) :
    lenSq (sub u v) = lenSq u + lenSq v - (dot u v + dot v u) := by
  simp only [lenSq, dot, sub, sq_sub]
  omega

/-- The same expansion for a sum: `|u + v|^2 = |u|^2 + |v|^2 + (dot u v + dot v u)`. -/
theorem lenSq_add (u v : Vec) :
    lenSq (add u v) = lenSq u + lenSq v + (dot u v + dot v u) := by
  simp only [lenSq, dot, add, sq_add]
  omega

/-- When the two vectors are perpendicular, both cross terms are zero. -/
theorem cross_terms_vanish (u v : Vec) (h : dot u v = 0) : dot u v + dot v u = 0 := by
  rw [h, dot_comm v u, h]
  omega

/-! ## Step 4: the Pythagorean theorem -/

/-- **The Pythagorean theorem.** If the legs `u` and `v` are perpendicular, then
the squared length of the hypotenuse `u - v` is the sum of the squared lengths
of the two legs. -/
theorem pythagoras (u v : Vec) (h : dot u v = 0) : lenSq (sub u v) = lenSq u + lenSq v := by
  calc
    lenSq (sub u v) = lenSq u + lenSq v - (dot u v + dot v u) := lenSq_sub u v
    _ = lenSq u + lenSq v - 0 := by rw [cross_terms_vanish u v h]
    _ = lenSq u + lenSq v := by rw [Int.sub_zero]

/-- The parallelogram form: if `u` and `v` are perpendicular then
`|u + v|^2 = |u|^2 + |v|^2`. -/
theorem pythagoras_add (u v : Vec) (h : dot u v = 0) : lenSq (add u v) = lenSq u + lenSq v := by
  calc
    lenSq (add u v) = lenSq u + lenSq v + (dot u v + dot v u) := lenSq_add u v
    _ = lenSq u + lenSq v + 0 := by rw [cross_terms_vanish u v h]
    _ = lenSq u + lenSq v := by rw [Int.add_zero]

/-- The same theorem written directly in coordinates: if `a*c + b*d = 0` then
the distance between `(a, b)` and `(c, d)` satisfies the Pythagorean identity.
This is the statement the human walkthrough discusses. -/
theorem pythagoras_coords (a b c d : Int) (h : a * c + b * d = 0) :
    (a - c) * (a - c) + (b - d) * (b - d) = (a * a + b * b) + (c * c + d * d) := by
  -- Expand both squares, then line the cross terms up with the hypothesis by
  -- commutativity, so that the same products appear on both sides.
  rw [sq_sub a c, sq_sub b d, Int.mul_comm c a, Int.mul_comm d b]
  omega

/-! ## Step 5: the converse

If the Pythagorean identity holds for the triangle, then the angle is right.
The proof needs one extra fact: an integer whose double is zero is itself zero. -/

/-- **Converse.** If `|u - v|^2 = |u|^2 + |v|^2` then `dot u v = 0`. -/
theorem converse (u v : Vec) (h : lenSq (sub u v) = lenSq u + lenSq v) : dot u v = 0 := by
  have hcross : dot u v + dot v u = 0 := by
    have hsub := lenSq_sub u v
    omega
  have hsym : dot u v = dot v u := dot_comm u v
  omega

end Pythagoras

/-! ## A concrete check

The right triangle with vertices `(0, 0)`, `(3, 0)` and `(0, 4)` has legs of
squared length 9 and 16, and its hypotenuse has squared length 25. -/
example : Pythagoras.lenSq (Pythagoras.sub (3, 4) (0, 0))
    = Pythagoras.lenSq (3, 0) + Pythagoras.lenSq (0, 4) := by
  decide
