import Std

/- Integer certificates for the degree-16 thresholds.  All denominators are
   explicit. X/Y = c*a^15 for a=697/1000 and c=1/(1-1.4*a^15). -/
namespace Load

def X : Nat := 5*697^15
def Y : Nat := 5*1000^15 - 7*697^15
def cost (z d w : Nat) :=
  51000*100000*z + 55361*100000*d + 55361*3216*w

theorem denominators : 7*697^15 < 5*1000^15 ∧ 0 < Y := by decide +kernel

-- In units of 10^-10, z zero incidences, d assigned demand incidences,
-- and w weighted windows contribute at most cost z d w before scaling.
theorem charge (z d w : Nat) (hz : z ≤ 15) (hd : d ≤ 30) (hw : w ≤ 14) :
    X * cost z d w * 10000 < 1098 * Y * 10000000000 := by
  have h : cost z d w ≤ cost 15 30 14 := by unfold cost; omega
  exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_right 10000 (Nat.mul_le_mul_left X h))
    (by decide +kernel)

-- Use denominator 10^5 for 1+h+T-a-hb, with T replaced by .1098.
theorem strictLoad :
    let gap := 100000+51000+10980-69700-51*376
    0 < gap ∧ gap^2 < 4*697*376*51*100 := by decide +kernel

-- 15(1-a)c U a^14 < .04066 and c a^15 L < .000146239.
theorem missCosts :
    15*303*1392*X*100000 < 4066*697*1000*Y ∧
    32648*X*1000000000 < 146239*1000000*Y := by decide +kernel

theorem threshold (n : Nat) (hn : n ≤ 13398) :
    40660000+146239*n < 2000000000 := by omega

theorem outside : 40660000+146239*13399 ≥ 2000000000 := by decide

#print axioms denominators
#print axioms charge
#print axioms strictLoad
#print axioms missCosts
#print axioms threshold
#print axioms outside
end Load
