import Mathlib.Init.Data.Nat.Notation
import Init.Data.Nat.Lemmas

namespace LocalMathAudit

private theorem below_three (r : ℕ) (h : r < 3) :
    r = 0 ∨ r = 1 ∨ r = 2 := by
  cases r with
  | zero => exact Or.inl rfl
  | succ s =>
    cases s with
    | zero => exact Or.inr (Or.inl rfl)
    | succ t =>
      cases t with
      | zero => exact Or.inr (Or.inr rfl)
      | succ u =>
        have impossible : u < 0 :=
          Nat.lt_of_succ_lt_succ (Nat.lt_of_succ_lt_succ (Nat.lt_of_succ_lt_succ h))
        exact False.elim (Nat.not_lt_zero u impossible)

private theorem square_residue (n : ℕ) :
    (n % 3 = 0 ∧ n ^ 2 % 3 = 0) ∨ n ^ 2 % 3 = 1 := by
  have square_mod : n ^ 2 % 3 = (n % 3 * (n % 3)) % 3 := by
    calc
      n ^ 2 % 3 = (n ^ 1 * n) % 3 := congrArg (fun k : ℕ => k % 3) (Nat.pow_succ n 1)
      _ = (n * n) % 3 := by rw [Nat.pow_one]
      _ = (n % 3 * (n % 3)) % 3 := Nat.mul_mod n n 3
  rcases below_three (n % 3) (Nat.mod_lt n (Nat.zero_lt_succ 2)) with h | h | h
  · exact Or.inl ⟨h, by rw [square_mod, h]⟩
  · exact Or.inr (by rw [square_mod, h])
  · exact Or.inr (by rw [square_mod, h])

theorem three_dvd_both_of_dvd_sum_of_squares (a b : ℕ)
    (h : 3 ∣ a ^ 2 + b ^ 2) : 3 ∣ a ∧ 3 ∣ b := by
  have zero_sum : ((a ^ 2 % 3) + (b ^ 2 % 3)) % 3 = 0 :=
    (Nat.add_mod (a ^ 2) (b ^ 2) 3).symm.trans (Nat.mod_eq_zero_of_dvd h)
  rcases square_residue a with ⟨ha, hsa⟩ | hsa
  · rcases square_residue b with ⟨hb, _⟩ | hsb
    · exact ⟨Nat.dvd_of_mod_eq_zero ha, Nat.dvd_of_mod_eq_zero hb⟩
    · rw [hsa, hsb] at zero_sum
      exact False.elim (Nat.succ_ne_zero 0 zero_sum)
  · rcases square_residue b with ⟨_, hsb⟩ | hsb
    · rw [hsa, hsb] at zero_sum
      exact False.elim (Nat.succ_ne_zero 0 zero_sum)
    · rw [hsa, hsb] at zero_sum
      exact False.elim (Nat.succ_ne_zero 1 zero_sum)

end LocalMathAudit

#print axioms LocalMathAudit.three_dvd_both_of_dvd_sum_of_squares
