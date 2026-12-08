import Pythagoras

/-!
This file prints the axioms that each theorem depends on. It is the guard
against hidden gaps: any proof that used `sorry`, or that leaned on an axiom
someone added, would report that axiom here.
-/

#print axioms Pythagoras.sq_add
#print axioms Pythagoras.sq_sub
#print axioms Pythagoras.dot_comm
#print axioms Pythagoras.dot_add
#print axioms Pythagoras.lenSq_sub
#print axioms Pythagoras.lenSq_add
#print axioms Pythagoras.cross_terms_vanish
#print axioms Pythagoras.pythagoras
#print axioms Pythagoras.pythagoras_add
#print axioms Pythagoras.pythagoras_coords
#print axioms Pythagoras.converse
