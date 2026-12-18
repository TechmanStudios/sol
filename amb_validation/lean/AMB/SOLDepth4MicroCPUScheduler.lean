/-
  AMB.SOLDepth4MicroCPUScheduler
  ==============================
  Verbatim Lean 4.36.0 Archive of `v0.58.0` Live Hybrid (`Stage-A=high` / `Stage-B=low`)
  Proof-Carrying Discoveries (`C160`–`C163`):
    - `C160` (`L5`): `AMB.Lumina.ProgramCounterBranch2Bit` (`[]` — zero axioms)
    - `C161` (`L6`): `AMB.Lumina.Depth4StoredProgramMicroCPU2Bit` (`[propext]`, `[]` witness)
    - `C162` (`W3`): `AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness` (`[propext, Quot.sound]`)
    - `C163` (`W4`): `AMB.WaveguideScheduler.BranchDiamondPredicationSoundness` (`[]` — zero axioms)
-/

namespace AMB.Lumina.ProgramCounterBranch2Bit

def b2n (b : Bool) : Nat :=
  if b then 1 else 0

def pcVal (pc0 pc1 : Bool) : Nat :=
  2 * b2n pc1 + b2n pc0

def halfAdder (x y : Bool) : Bool × Bool :=
  (xor x y, and x y)

def mux2 (a b sel : Bool) : Bool :=
  or (and a (not sel)) (and b sel)

def dLatchNext (d en q : Bool) : Bool :=
  or (and en d) (and (not en) q)

def pcStep (en br t0 t1 pc0 pc1 : Bool) : Bool × Bool :=
  let (inc0, c0) := halfAdder pc0 true
  let inc1 := xor pc1 c0
  let next0 := mux2 inc0 t0 br
  let next1 := mux2 inc1 t1 br
  (dLatchNext next0 en pc0, dLatchNext next1 en pc1)

def pcInc4 (pc0 pc1 : Bool) : Bool × Bool :=
  let s1 := pcStep true false false false pc0 pc1
  let s2 := pcStep true false false false s1.1 s1.2
  let s3 := pcStep true false false false s2.1 s2.2
  pcStep true false false false s3.1 s3.2

theorem program_counter_branch_2bit_sound :
    ∀ br t0 t1 pc0 pc1 : Bool,
      pcStep false br t0 t1 pc0 pc1 = (pc0, pc1) ∧
      pcStep true true t0 t1 pc0 pc1 = (t0, t1) ∧
      (let (n0, n1) := pcStep true false t0 t1 pc0 pc1; pcVal n0 n1 = (pcVal pc0 pc1 + 1) % 4) ∧
      pcInc4 pc0 pc1 = (pc0, pc1) := by
  intro br t0 t1 pc0 pc1
  cases br <;> cases t0 <;> cases t1 <;> cases pc0 <;> cases pc1 <;> exact ⟨rfl, rfl, rfl, rfl⟩

theorem program_counter_branch_2bit_witness :
    ∃ pc0 pc1 : Bool,
      pcStep true false false false pc0 pc1 = (false, false) ∧
      pcStep true true false true false false = (false, true) := by
  exact ⟨true, true, rfl, rfl⟩

end AMB.Lumina.ProgramCounterBranch2Bit

namespace AMB.Lumina.Depth4StoredProgramMicroCPU2Bit

structure Inst4 where
  op : Bool
  b0 : Bool
  b1 : Bool
  jnz : Bool
  deriving DecidableEq

structure CPUState where
  pc0 : Bool
  pc1 : Bool
  acc0 : Bool
  acc1 : Bool
  deriving DecidableEq

structure ROM4 where
  i0 : Inst4
  i1 : Inst4
  i2 : Inst4
  i3 : Inst4
  deriving DecidableEq

def mux2 (a b sel : Bool) : Bool :=
  or (and a (not sel)) (and b sel)

def mux2Inst (a b : Inst4) (sel : Bool) : Inst4 :=
  { op := mux2 a.op b.op sel
  , b0 := mux2 a.b0 b.b0 sel
  , b1 := mux2 a.b1 b.b1 sel
  , jnz := mux2 a.jnz b.jnz sel }

def fetchROM (rom : ROM4) (pc0 pc1 : Bool) : Inst4 :=
  mux2Inst (mux2Inst rom.i0 rom.i1 pc0) (mux2Inst rom.i2 rom.i3 pc0) pc1

def halfAdder (a b : Bool) : Bool × Bool :=
  (xor a b, and a b)

def fullAdder (a b cin : Bool) : Bool × Bool :=
  let (s1, c1) := halfAdder a b
  let (sum, c2) := halfAdder s1 cin
  (sum, or c1 c2)

def rippleAdder2Bit (a0 b0 a1 b1 : Bool) : Bool × Bool × Bool :=
  let (s0, c0) := halfAdder a0 b0
  let (s1, cout) := fullAdder a1 b1 c0
  (s0, s1, cout)

def microALU2Bit (op a0 b0 a1 b1 : Bool) : Bool × Bool × Bool :=
  let (add0, add1, cout) := rippleAdder2Bit a0 b0 a1 b1
  let xor0 := xor a0 b0
  let xor1 := xor a1 b1
  (mux2 xor0 add0 op, mux2 xor1 add1 op, mux2 false cout op)

def dLatchNext (d en q : Bool) : Bool :=
  mux2 q d en

def pcStep (runEn takeBr t0 t1 pc0 pc1 : Bool) : Bool × Bool :=
  let (inc0, inc1, _cout) := rippleAdder2Bit pc0 true pc1 false
  let nxt0 := mux2 inc0 t0 takeBr
  let nxt1 := mux2 inc1 t1 takeBr
  (dLatchNext nxt0 runEn pc0, dLatchNext nxt1 runEn pc1)

def cpuStep (runEn : Bool) (rom : ROM4) (s : CPUState) : CPUState :=
  let inst := fetchROM rom s.pc0 s.pc1
  let takeBr := and inst.jnz (or s.acc0 s.acc1)
  let accWe := and runEn (not inst.jnz)
  let (y0, y1, _cout) := microALU2Bit inst.op s.acc0 inst.b0 s.acc1 inst.b1
  let (npc0, npc1) := pcStep runEn takeBr inst.b0 inst.b1 s.pc0 s.pc1
  let nacc0 := dLatchNext y0 accWe s.acc0
  let nacc1 := dLatchNext y1 accWe s.acc1
  { pc0 := npc0, pc1 := npc1, acc0 := nacc0, acc1 := nacc1 }

def cpuRunN : Nat → Bool → ROM4 → CPUState → CPUState
  | 0, _runEn, _rom, s => s
  | n + 1, runEn, rom, s => cpuRunN n runEn rom (cpuStep runEn rom s)

def countdownROM : ROM4 :=
  { i0 := { op := true, b0 := false, b1 := true, jnz := false }
  , i1 := { op := true, b0 := true, b1 := true, jnz := false }
  , i2 := { op := false, b0 := true, b1 := false, jnz := true }
  , i3 := { op := false, b0 := true, b1 := true, jnz := false } }

theorem mux2_false (a b : Bool) : mux2 a b false = a := by
  cases a <;> cases b <;> rfl

theorem dLatchNext_false (d q : Bool) : dLatchNext d false q = q := by
  exact mux2_false q d

theorem depth4_stored_program_micro_cpu_2bit_sound :
    ∀ (rom : ROM4) (s : CPUState),
      cpuStep false rom s = s ∧
      ((fetchROM rom s.pc0 s.pc1).jnz = true →
        (cpuStep true rom s).acc0 = s.acc0 ∧ (cpuStep true rom s).acc1 = s.acc1) ∧
      cpuRunN 6 true countdownROM { pc0 := false, pc1 := false, acc0 := false, acc1 := false } =
        { pc0 := false, pc1 := false, acc0 := true, acc1 := true } := by
  intro rom s
  refine ⟨?_, ?_, ?_⟩
  · cases s with
    | mk _ _ _ _ =>
      simp [cpuStep, pcStep, dLatchNext, mux2_false]
  · intro hjnz
    simp [cpuStep, hjnz, dLatchNext, mux2_false]
  · rfl

theorem depth4_stored_program_micro_cpu_2bit_witness :
    ∃ s0 : CPUState,
      cpuRunN 3 true countdownROM s0 = { pc0 := true, pc1 := false, acc0 := true, acc1 := false } ∧
      cpuRunN 6 true countdownROM s0 = { pc0 := false, pc1 := false, acc0 := true, acc1 := true } :=
  ⟨{ pc0 := false, pc1 := false, acc0 := false, acc1 := false }, ⟨rfl, rfl⟩⟩

end AMB.Lumina.Depth4StoredProgramMicroCPU2Bit

namespace AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness

structure OpEffect where
  readReg : Option Nat
  writeReg : Option Nat
  readChan : Option Nat
  writeChan : Option Nat
  payload : Nat
  isFence : Bool
  deriving DecidableEq

def optOverlap (x y : Option Nat) : Bool :=
  match x, y with
  | some a, some b => a == b
  | _, _ => false

def hasScoreboardHazard (e1 e2 : OpEffect) : Bool :=
  e1.isFence || e2.isFence ||
  optOverlap e1.writeReg e2.readReg || optOverlap e1.readReg e2.writeReg || optOverlap e1.writeReg e2.writeReg ||
  optOverlap e1.writeChan e2.readChan || optOverlap e1.readChan e2.writeChan || optOverlap e1.writeChan e2.writeChan ||
  optOverlap e1.readChan e2.readChan

def schedulePair (e1 e2 : OpEffect) : Nat × Nat :=
  (0, if hasScoreboardHazard e1 e2 then 1 else 0)

def execWrite (st : (Nat → Nat) × (Nat → Nat)) (e : OpEffect) : (Nat → Nat) × (Nat → Nat) :=
  let regs' := match e.writeReg with
    | some r => (fun i => if i = r then e.payload else st.1 i)
    | none => st.1
  let chans' := match e.writeChan with
    | some c => (fun i => if i = c then e.payload else st.2 i)
    | none => st.2
  (regs', chans')

theorem scoreboard_channel_wavefront_sound : ∀ (e1 e2 : OpEffect),
    ((schedulePair e1 e2).1 = (schedulePair e1 e2).2 → hasScoreboardHazard e1 e2 = false) ∧
    (hasScoreboardHazard e1 e2 = true → (schedulePair e1 e2).1 < (schedulePair e1 e2).2) ∧
    (∀ (st : (Nat → Nat) × (Nat → Nat)) (c1 c2 v1 v2 : Nat), c1 ≠ c2 →
      let s1 : OpEffect := { readReg := none, writeReg := none, readChan := none, writeChan := some c1, payload := v1, isFence := false };
      let s2 : OpEffect := { readReg := none, writeReg := none, readChan := none, writeChan := some c2, payload := v2, isFence := false };
      ∀ k : Nat, (execWrite (execWrite st s1) s2).2 k = (execWrite (execWrite st s2) s1).2 k) := by
  intro e1 e2
  refine ⟨?_, ?_, ?_⟩
  · unfold schedulePair
    cases hasScoreboardHazard e1 e2 <;> simp
  · intro h
    unfold schedulePair
    simp [h]
  · intro st c1 c2 v1 v2 hne s1 s2 k
    simp only [s1, s2, execWrite]
    split <;> split <;> first | rfl | omega

theorem scoreboard_channel_wavefront_witness :
    ∃ (e_par1 e_par2 e_raw : OpEffect),
      schedulePair e_par1 e_par2 = (0, 0) ∧ schedulePair e_par1 e_raw = (0, 1) := by
  refine ⟨
    { readReg := none, writeReg := none, readChan := none, writeChan := some 0, payload := 10, isFence := false },
    { readReg := none, writeReg := none, readChan := none, writeChan := some 1, payload := 20, isFence := false },
    { readReg := none, writeReg := none, readChan := some 0, writeChan := none, payload := 0, isFence := false },
    ?_⟩
  decide

end AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness

namespace AMB.WaveguideScheduler.BranchDiamondPredicationSoundness

inductive ArmKind where
  | pureALU (val : Nat) (writesFlags : Bool)
  | memStore (addr val : Nat)
  | nestedBranch
  deriving DecidableEq

inductive PostMergeOp where
  | clobberFlagsALU (mask : Nat)
  | branchReadsFlags
  deriving DecidableEq

structure MachineState where
  (reg : Nat)
  (flags : Nat)
  (mem : Nat)
  deriving DecidableEq

def isArmSafe (arm : ArmKind) (post : PostMergeOp) : Bool :=
  match arm with
  | ArmKind.pureALU _ wf =>
    if wf then
      match post with
      | PostMergeOp.clobberFlagsALU _ => true
      | PostMergeOp.branchReadsFlags => false
    else true
  | ArmKind.memStore _ _ => false
  | ArmKind.nestedBranch => false

def admitIfElseDiamond (thenArm elseArm : ArmKind) (post : PostMergeOp) : Bool :=
  and (isArmSafe thenArm post) (isArmSafe elseArm post)

def applyPost (post : PostMergeOp) (s : MachineState) : MachineState :=
  match post with
  | PostMergeOp.clobberFlagsALU m => { s with flags := m }
  | PostMergeOp.branchReadsFlags => s

def execArm (arm : ArmKind) (s : MachineState) : MachineState :=
  match arm with
  | ArmKind.pureALU v wf => { s with reg := v, flags := if wf then v else s.flags }
  | ArmKind.memStore _ v => { s with mem := v }
  | ArmKind.nestedBranch => s

def execBranchingIfElse (taken : Bool) (thenArm elseArm : ArmKind) (post : PostMergeOp) (s : MachineState) : MachineState :=
  applyPost post (if taken then execArm elseArm s else execArm thenArm s)

def execPredicatedSelect (taken : Bool) (thenArm elseArm : ArmKind) (post : PostMergeOp) (s : MachineState) : MachineState :=
  let sThen := execArm thenArm s
  let sElse := execArm elseArm s
  applyPost post { reg := if taken then sElse.reg else sThen.reg, flags := s.flags, mem := s.mem }

theorem branch_diamond_predication_sound :
    ∀ (taken : Bool) (thenArm elseArm : ArmKind) (post : PostMergeOp) (s : MachineState) (a v : Nat),
      admitIfElseDiamond (ArmKind.memStore a v) elseArm post = false ∧
      admitIfElseDiamond (ArmKind.pureALU v true) elseArm PostMergeOp.branchReadsFlags = false ∧
      (admitIfElseDiamond thenArm elseArm post = true →
        execPredicatedSelect taken thenArm elseArm post s = execBranchingIfElse taken thenArm elseArm post s) := by
  intro taken thenArm elseArm post s a v
  refine ⟨rfl, rfl, ?_⟩
  cases s
  cases thenArm with
  | memStore _ _ => intro h; cases h
  | nestedBranch => intro h; cases h
  | pureALU _ wf1 =>
    cases elseArm with
    | memStore _ _ =>
      cases wf1 <;> cases post <;> (intro h; cases h)
    | nestedBranch =>
      cases wf1 <;> cases post <;> (intro h; cases h)
    | pureALU _ wf2 =>
      cases taken <;> cases wf1 <;> cases wf2 <;> cases post <;> (intro h; first | rfl | cases h)

theorem branch_diamond_predication_witness :
    ∃ (d_then d_else : ArmKind) (p : PostMergeOp),
      admitIfElseDiamond d_then d_else p = true ∧
      (execPredicatedSelect false d_then d_else p { reg := 0, flags := 0, mem := 7 }).reg = 17 ∧
      (execPredicatedSelect true d_then d_else p { reg := 0, flags := 0, mem := 7 }).reg = 42 := by
  refine ⟨ArmKind.pureALU 17 true, ArmKind.pureALU 42 false, PostMergeOp.clobberFlagsALU 1, ?_⟩
  exact ⟨rfl, rfl, rfl⟩

end AMB.WaveguideScheduler.BranchDiamondPredicationSoundness
