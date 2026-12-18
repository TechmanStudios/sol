/-
  AMB.SOLDepth3ALUWaveguideChannels
  ==================================
  Verbatim Lean 4.36.0 Archive of `v0.57.0` Live Hybrid (`Stage-A=high` / `Stage-B=low`)
  Proof-Carrying Discoveries (`C156`–`C159`):
    - `C156` (`L3`): `AMB.Lumina.Depth3MicroALU2Bit` (`[]` — zero axioms)
    - `C157` (`L4`): `AMB.Lumina.StatefulAccumulator2Bit` (`[]` — zero axioms)
    - `C158` (`W1`): `AMB.WaveguideChannel.MultiChannelIsolationAndFanout` (`[propext]`)
    - `C159` (`W2`): `AMB.WaveguideChannel.PredicatedMemorySafetyGate` (`[propext]`)
-/

namespace AMB.Lumina.Depth3MicroALU2Bit

-- Bit to natural number conversion
def b2n (b : Bool) : Nat :=
  if b then 1 else 0

-- Depth-3 hardware primitives
def halfAdder (x y : Bool) : Bool × Bool :=
  (xor x y, and x y)

def fullAdder (x y cin : Bool) : Bool × Bool :=
  (xor (xor x y) cin, or (or (and x y) (and x cin)) (and y cin))

def mux2 (a b sel : Bool) : Bool :=
  or (and a (not sel)) (and b sel)

-- Depth-2 ripple carry adder
def rippleAdder2Bit (a0 b0 a1 b1 : Bool) : Bool × Bool × Bool :=
  let (s0, c0) := halfAdder a0 b0
  let (s1, cout) := fullAdder a1 b1 c0
  (s0, s1, cout)

-- Depth-1 2-bit Micro-ALU
def microALU2Bit (op a0 b0 a1 b1 : Bool) : Bool × Bool × Bool :=
  let xor0 := xor a0 b0
  let xor1 := xor a1 b1
  let (s0, s1, c_add) := rippleAdder2Bit a0 b0 a1 b1
  (mux2 xor0 s0 op, mux2 xor1 s1 op, and op c_add)

-- Soundness Theorem for Depth-3 Hierarchical 2-Bit Micro-ALU
theorem depth3_micro_alu_2bit_sound :
    ∀ a0 b0 a1 b1 : Bool,
      microALU2Bit false a0 b0 a1 b1 = (xor a0 b0, xor a1 b1, false) ∧
      (let (y0, y1, cout) := microALU2Bit true a0 b0 a1 b1;
       4 * b2n cout + 2 * b2n y1 + b2n y0 = (2 * b2n a1 + b2n a0) + (2 * b2n b1 + b2n b0)) := by
  intro a0 b0 a1 b1
  cases a0 <;> cases b0 <;> cases a1 <;> cases b1 <;> exact ⟨rfl, rfl⟩

-- Concrete Witness Theorem
theorem depth3_micro_alu_2bit_witness :
    ∃ a0 b0 a1 b1 : Bool,
      microALU2Bit true a0 b0 a1 b1 = (false, true, true) ∧
      microALU2Bit false a0 b0 a1 b1 = (false, false, false) :=
  ⟨true, true, true, true, ⟨rfl, rfl⟩⟩

end AMB.Lumina.Depth3MicroALU2Bit

-- Formalization of the Multi-Instance 2-Bit Gated Accumulator & Coupled ALU Datapath Moore-Machine Theorem
-- Lean 4.36.0 core prelude only, zero external axioms.

namespace AMB.Lumina.StatefulAccumulator2Bit

-- Single-bit gated D-latch state transition function
def dLatchNext (d en q : Bool) : Bool :=
  or (and en d) (and (not en) q)

-- Dual-rail 2-bit gated accumulator step yielding differential output pairs ((n0, ~n0), (n1, ~n1))
def acc2BitStep (d0 d1 en q0 q1 : Bool) : (Bool × Bool) × (Bool × Bool) :=
  let n0 := dLatchNext d0 en q0
  let n1 := dLatchNext d1 en q1
  ((n0, not n0), (n1, not n1))

-- Next-state projection for the 2-bit gated accumulator Moore machine
def acc2BitNextState (d0 d1 en q0 q1 : Bool) : Bool × Bool :=
  (dLatchNext d0 en q0, dLatchNext d1 en q1)

-- Universal soundness theorem covering write transparency, bus-glitch immunity, and dual-rail differential invariant
theorem stateful_accumulator_2bit_sound :
    ∀ d0 d1 g0 g1 q0 q1 : Bool,
      acc2BitNextState d0 d1 true q0 q1 = (d0, d1) ∧
      acc2BitNextState g0 g1 false (dLatchNext d0 true q0) (dLatchNext d1 true q1) = (d0, d1) ∧
      (let ((n0, n0b), (n1, n1b)) := acc2BitStep d0 d1 false q0 q1
       xor n0 n0b = true ∧ xor n1 n1b = true) := by
  intro d0 d1 g0 g1 q0 q1
  cases d0 <;> cases d1 <;> cases g0 <;> cases g1 <;> cases q0 <;> cases q1 <;> exact ⟨rfl, rfl, rfl, rfl⟩

-- Existential witness of the trajectory: initial 00 -> load 01 -> hold across 11 bus glitch -> retained 01
theorem stateful_accumulator_2bit_witness :
    ∃ q0 q1 : Bool,
      q0 = false ∧
      q1 = false ∧
      acc2BitNextState false true true q0 q1 = (false, true) ∧
      (let (s0, s1) := acc2BitNextState false true true q0 q1
       acc2BitNextState true true false s0 s1 = (false, true)) ∧
      (let ((n0, n0b), (n1, n1b)) := acc2BitStep true true false false true
       (n0, n1) = (false, true) ∧ xor n0 n0b = true ∧ xor n1 n1b = true) := by
  exact ⟨false, false, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

end AMB.Lumina.StatefulAccumulator2Bit

-- 8-Channel Waveguide Sandbox State Machine Verification
-- Formalizes WG_CHAN_SEND, WG_CHAN_RECV (clear-on-recv), and WG_CHAN_ROUTE

namespace AMB.WaveguideChannel.MultiChannelIsolationAndFanout

structure ChanSlot where
  valid : Bool
  val : Nat
  deriving DecidableEq

def emptyBank : Fin 8 → ChanSlot :=
  fun _ => { valid := false, val := 0 }

def wgSend (bank : Fin 8 → ChanSlot) (ch : Fin 8) (v : Nat) : Fin 8 → ChanSlot :=
  fun i => if i = ch then { valid := true, val := v } else bank i

def wgRecvClear (bank : Fin 8 → ChanSlot) (ch : Fin 8) : (Nat × Bool) × (Fin 8 → ChanSlot) :=
  let slot := bank ch
  if slot.valid then
    ((slot.val, false), fun i => if i = ch then { valid := false, val := 0 } else bank i)
  else
    ((0, true), bank)

def wgRoute (bank : Fin 8 → ChanSlot) (dst src : Fin 8) (mask : Nat) : Fin 8 → ChanSlot :=
  if mask = 0 then bank
  else fun i => if i = dst then bank src else bank i

theorem multi_channel_isolation_and_fanout_sound :
    ∀ (bank : Fin 8 → ChanSlot) (c1 c2 : Fin 8) (v m : Nat),
      (c1 ≠ c2 → wgSend bank c1 v c2 = bank c2) ∧
      (let r1 := wgRecvClear (wgSend bank c1 v) c1
       r1.1 = (v, false) ∧ (wgRecvClear r1.2 c1).1 = (0, true)) ∧
      (wgRoute bank c2 c1 0 = bank ∧
       (m > 0 → wgRoute (wgSend bank c1 v) c2 c1 m c2 = { valid := true, val := v })) := by
  intro bank c1 c2 v m
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro hne
    have hne' : ¬(c2 = c1) := fun h => hne h.symm
    simp [wgSend, hne']
  · simp [wgSend, wgRecvClear]
  · rfl
  · intro hm
    have hmnz : ¬(m = 0) := Nat.ne_of_gt hm
    simp [wgRoute, wgSend, hmnz]

theorem multi_channel_isolation_and_fanout_witness :
    ∃ (c_src c_dst c_idle : Fin 8) (v : Nat),
      v = 55 ∧
      c_src.val = 0 ∧
      c_dst.val = 1 ∧
      c_idle.val = 7 ∧
      (wgRecvClear (wgRoute (wgSend emptyBank c_src v) c_dst c_src 1) c_dst).1 = (55, false) ∧
      (wgRecvClear (wgRecvClear (wgRoute (wgSend emptyBank c_src v) c_dst c_src 1) c_dst).2 c_dst).1 = (0, true) ∧
      wgRoute (wgSend emptyBank c_src v) c_dst c_src 1 c_idle = { valid := false, val := 0 } := by
  refine ⟨⟨0, by decide⟩, ⟨1, by decide⟩, ⟨7, by decide⟩, 55, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

end AMB.WaveguideChannel.MultiChannelIsolationAndFanout

-- Micro-ISA v1 Predicated Memory-Safety & Static-Alias Admission Gate
-- Self-contained Lean 4.36.0 core prelude module

namespace AMB.WaveguideChannel.PredicatedMemorySafetyGate

inductive AddrOperand where
  | staticImm (addr : Nat)
  | dynamicReg (reg : Nat)
  deriving DecidableEq

inductive PredicatedMemInst where
  | ploadRO (pred : Bool) (addrTrue addrFalse : AddrOperand)
  | pstoreWO (pred : Bool) (addr : AddrOperand) (val : Nat)
  deriving DecidableEq

def isStaticAddr : AddrOperand → Bool
  | AddrOperand.staticImm _ => true
  | AddrOperand.dynamicReg _ => false

def admitPredicatedInst : PredicatedMemInst → Bool
  | PredicatedMemInst.ploadRO _ at_ af => and (isStaticAddr at_) (isStaticAddr af)
  | PredicatedMemInst.pstoreWO _ _ _ => false

def execAdmittedMem (mem : Nat → Nat) (inst : PredicatedMemInst) : Option Nat × (Nat → Nat) :=
  match inst with
  | PredicatedMemInst.ploadRO p (AddrOperand.staticImm at_) (AddrOperand.staticImm af) =>
      (some (if p then mem at_ else mem af), mem)
  | _ => (none, mem)

theorem predicated_memory_safety_gate_sound :
    ∀ (mem : Nat → Nat) (inst : PredicatedMemInst) (p : Bool) (a : AddrOperand) (v : Nat),
      admitPredicatedInst (PredicatedMemInst.pstoreWO p a v) = false ∧
      (admitPredicatedInst (PredicatedMemInst.ploadRO p (AddrOperand.dynamicReg v) a) = false ∧
       admitPredicatedInst (PredicatedMemInst.ploadRO p a (AddrOperand.dynamicReg v)) = false) ∧
      ((execAdmittedMem mem inst).2 = mem ∧
       (∀ at_ af : Nat,
         (execAdmittedMem mem (PredicatedMemInst.ploadRO p (AddrOperand.staticImm at_) (AddrOperand.staticImm af))).1 =
         some (if p then mem at_ else mem af))) := by
  intro mem inst p a v
  constructor
  · rfl
  · constructor
    · constructor
      · rfl
      · cases a <;> rfl
    · constructor
      · cases inst with
        | ploadRO _ at_ af =>
          cases at_ <;> cases af <;> rfl
        | pstoreWO _ _ _ =>
          rfl
      · intro at_ af
        rfl

theorem predicated_memory_safety_gate_witness :
    ∃ (inst_ok inst_bad_store inst_bad_alias : PredicatedMemInst),
      admitPredicatedInst inst_ok = true ∧
      admitPredicatedInst inst_bad_store = false ∧
      admitPredicatedInst inst_bad_alias = false ∧
      (execAdmittedMem (fun x => x + 10) inst_ok).1 = some 14 :=
  ⟨PredicatedMemInst.ploadRO true (AddrOperand.staticImm 4) (AddrOperand.staticImm 8),
   PredicatedMemInst.pstoreWO true (AddrOperand.staticImm 4) 99,
   PredicatedMemInst.ploadRO false (AddrOperand.staticImm 4) (AddrOperand.dynamicReg 2),
   rfl, rfl, rfl, rfl⟩

end AMB.WaveguideChannel.PredicatedMemorySafetyGate
