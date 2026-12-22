import Std

/- The three-vertex window. The six-step trace tests use the kernel.
   Local slot order: red in, red out, two remaining slots.
   Vertices x,y,z occupy global slots 0..3, 4..7 and 8..11. -/
namespace Window

def codes : List Nat :=
  [1,2,3,16,17,18,21,22,23,32,33,34,37,38,39,48,51,53,54,55]

def accepts (t j p : Nat) : Bool :=
  p.testBit (if t.testBit (2*j+1) then 1 else 0)

def output (t j : Nat) := if t.testBit (2*j) then 2 else 1

abbrev Links := List (Nat × Nat)

def follow : Links → Nat → Nat
  | [], _ => 12
  | (a,b)::r, i => if i == a then b else if i == b then a else follow r i

def trace (L : Links) (t : Nat) : Nat → Nat → Bool
  | 0, i => i == 1
  | n+1, i =>
    let j := follow L i
    let k := j ^^^ output t (j/4)
    if n != 0 && k == 1 then false else trace L t n k

def test (a b c : Nat) (edges : Links) : Bool :=
  codes.foldl (fun bit t =>
    if accepts t 0 a && accepts t 1 b && accepts t 2 c then
      bit ^^ trace ((1,4)::(5,8)::edges) t 6 1
    else bit) false

theorem planted : test 1 1 1 [(0,9),(2,3),(6,7),(10,11)] = true := by decide

-- When y pairs 4 with 6 (type 2), all selectors there vanish.
theorem typeTwo (a c : Nat) (edges : Links) : test a 2 c edges = false := by
  simp [test, codes, accepts, Nat.testBit, List.foldl]

-- When y pairs 4 with 7 (type 3), 7 has the colour of 1--4 and 6
-- has the colour of 5--8. Each colour has four unmatched slots.
def match4 (a b c d : Nat) : List Links :=
  [[(a,b),(c,d)],[(a,c),(b,d)],[(a,d),(b,c)]]

def bad (a c : Nat) : Bool :=
  let x := 1 ^^^ a
  let z := 8 ^^^ c
  -- At x the two slots opposite edge 1 are 1 XOR the other two types.
  -- At z they are 8 XOR the two other types.
  let b := a%3+1
  let d := b%3+1
  let e := c%3+1
  let f := e%3+1
  (match4 x 7 (8 ^^^ e) (8 ^^^ f)).any fun red =>
    (match4 z 6 (1 ^^^ b) (1 ^^^ d)).any fun green =>
      test a 3 c (red ++ green)

set_option maxRecDepth 4096
set_option maxHeartbeats 2000000

theorem typeThree (a c : Fin 3) : bad (a.val+1) (c.val+1) = false := by
  have h : ([1,2,3] : List Nat).any (fun i => [1,2,3].any (bad i)) = false := by
    decide +kernel
  simp [List.any_cons] at h
  have ha : a.val = 0 ∨ a.val = 1 ∨ a.val = 2 := by omega
  have hc : c.val = 0 ∨ c.val = 1 ∨ c.val = 2 := by omega
  rcases ha with h1|h1|h1 <;> rcases hc with h2|h2|h2 <;>
    simp [h1,h2,h]

#print axioms planted
#print axioms typeTwo
#print axioms typeThree
end Window
