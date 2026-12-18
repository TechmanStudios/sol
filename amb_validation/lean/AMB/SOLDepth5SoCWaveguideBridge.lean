-- SOL-AMB v0.61.0: Writable Scratchpad RAM Depth-5 Load/Store SoC (Coding Library v5)
-- & Verified Lumina -> SOL-WAVEGUIDE-RC2 Cross-Target Compiler Bridge (C172-C175, Claims #206-#209)
-- Live-synthesized by Gemini 4 (Stage-A=high / Stage-B=low) and verified in Lean 4.36.0.

namespace AMB.Lumina.ScratchpadRegFile2x2Bit

structure Word2 where
  b0 : Bool
  b1 : Bool
  deriving DecidableEq

structure RegFileState where
  m0 : Word2
  m1 : Word2
  deriving DecidableEq

def stepRegFile (s : RegFileState) (we waddr : Bool) (wdata : Word2) : RegFileState :=
  if we then
    if waddr then { s with m1 := wdata } else { s with m0 := wdata }
  else
    s

def readRegFile (s : RegFileState) (raddr : Bool) : Word2 :=
  if raddr then s.m1 else s.m0

theorem scratchpad_regfile_2x2bit_sound :
    ∀ (s : RegFileState) (waddr : Bool) (wdata : Word2),
      stepRegFile s false waddr wdata = s ∧
      (stepRegFile s true false wdata).m0 = wdata ∧
      (stepRegFile s true false wdata).m1 = s.m1 ∧
      (stepRegFile s true true wdata).m1 = wdata ∧
      (stepRegFile s true true wdata).m0 = s.m0 ∧
      readRegFile (stepRegFile s true waddr wdata) waddr = wdata := by
  intro s waddr wdata
  cases waddr <;> simp [stepRegFile, readRegFile]

theorem scratchpad_regfile_2x2bit_witness :
    ∃ (s0 : RegFileState) (v0 v1 : Word2),
      v0 ≠ v1 ∧
      readRegFile (stepRegFile (stepRegFile s0 true false v0) true true v1) false = v0 ∧
      readRegFile (stepRegFile (stepRegFile s0 true false v0) true true v1) true = v1 := by
  refine ⟨⟨⟨false, false⟩, ⟨false, false⟩⟩, ⟨true, false⟩, ⟨false, true⟩, ?_⟩
  decide

end AMB.Lumina.ScratchpadRegFile2x2Bit

namespace AMB.Lumina.Depth5LoadStoreSoC2Bit

structure Instr5 where
  mem : Bool
  op : Bool
  imm : Nat
  jnz : Bool
  deriving DecidableEq

structure SoCState where
  pc : Nat
  acc : Nat
  m0 : Nat
  m1 : Nat
  deriving DecidableEq

def stepSoC (rom : Nat → Instr5) (runEn : Bool) (s : SoCState) : SoCState :=
  if !runEn then s
  else
    let ins := rom (s.pc % 4)
    let nextPc := (s.pc + 1) % 4
    if ins.jnz then { s with pc := if s.acc % 4 != 0 then ins.imm % 4 else nextPc }
    else if ins.mem then
      if ins.op then
        (if ins.imm % 2 == 0 then { s with pc := nextPc, m0 := s.acc % 4 } else { s with pc := nextPc, m1 := s.acc % 4 })
      else
        { s with pc := nextPc, acc := if ins.imm % 2 == 0 then s.m0 % 4 else s.m1 % 4 }
    else if ins.op then
      { s with pc := nextPc, acc := (s.acc + ins.imm) % 4 }
    else
      { s with pc := nextPc, acc := Nat.xor (s.acc % 4) (ins.imm % 4) }

def canonicalRom : Nat → Instr5
  | 0 => ⟨false, true, 3, false⟩
  | 1 => ⟨true, true, 1, false⟩
  | 2 => ⟨false, false, 3, false⟩
  | _ => ⟨true, false, 1, false⟩

def runCanonical4 (s0 : SoCState) : SoCState :=
  stepSoC canonicalRom true (stepSoC canonicalRom true (stepSoC canonicalRom true (stepSoC canonicalRom true s0)))

theorem depth5_load_store_soc_2bit_sound :
    ∀ (rom : Nat → Instr5) (s : SoCState),
      stepSoC rom false s = s ∧
      ((rom (s.pc % 4)).jnz = false ∧ (rom (s.pc % 4)).mem = true ∧ (rom (s.pc % 4)).op = true ∧ (rom (s.pc % 4)).imm % 2 = 1 →
        (stepSoC rom true s).m1 = s.acc % 4 ∧ (stepSoC rom true s).m0 = s.m0) := by
  intro rom s
  constructor
  · rfl
  · intro ⟨hjnz, hmem, hop, himm⟩
    simp [stepSoC, hjnz, hmem, hop, himm]

theorem depth5_load_store_soc_2bit_witness :
    ∃ (s0 : SoCState),
      s0.acc = 0 ∧
      (stepSoC canonicalRom true (stepSoC canonicalRom true s0)).m1 = 3 ∧
      (stepSoC canonicalRom true (stepSoC canonicalRom true (stepSoC canonicalRom true s0))).acc = 0 ∧
      (runCanonical4 s0).acc = 3 := by
  refine ⟨⟨0, 0, 0, 0⟩, ?_⟩
  decide

end AMB.Lumina.Depth5LoadStoreSoC2Bit

namespace AMB.Bridge.LuminaToWaveguideCompiler

structure Instr5 where
  mem : Bool
  op : Bool
  imm : Nat
  jnz : Bool
  deriving DecidableEq

structure SoCState where
  pc : Nat
  acc : Nat
  m0 : Nat
  m1 : Nat
  deriving DecidableEq

structure WaveguideState where
  r0 : Nat
  r1 : Nat
  cell0 : Nat
  cellStride4 : Nat
  deriving DecidableEq

def encodeSoC (s : SoCState) : WaveguideState :=
  ⟨s.pc % 4, s.acc % 4, s.m0 % 4, s.m1 % 4⟩

def decodeWG (w : WaveguideState) : SoCState :=
  ⟨w.r0 % 4, w.r1 % 4, w.cell0 % 4, w.cellStride4 % 4⟩

def stepLuminaSoC (rom : Nat → Instr5) (runEn : Bool) (s : SoCState) : SoCState :=
  let sN : SoCState := ⟨s.pc % 4, s.acc % 4, s.m0 % 4, s.m1 % 4⟩
  if !runEn then sN else
  let ins := rom sN.pc
  let nxt := (sN.pc + 1) % 4
  if ins.jnz then { sN with pc := if sN.acc != 0 then ins.imm % 4 else nxt }
  else if ins.mem then
    if ins.op then (if ins.imm % 2 == 0 then { sN with pc := nxt, m0 := sN.acc } else { sN with pc := nxt, m1 := sN.acc })
    else { sN with pc := nxt, acc := if ins.imm % 2 == 0 then sN.m0 else sN.m1 }
  else if ins.op then { sN with pc := nxt, acc := (sN.acc + (ins.imm % 4)) % 4 }
  else { sN with pc := nxt, acc := (Nat.xor sN.acc (ins.imm % 4)) % 4 }

def execWaveguideLowered (rom : Nat → Instr5) (runEn : Bool) (w : WaveguideState) : WaveguideState :=
  let r0 := w.r0 % 4
  let r1 := w.r1 % 4
  let c0 := w.cell0 % 4
  let c4 := w.cellStride4 % 4
  if !runEn then ⟨r0, r1, c0, c4⟩ else
  let ins := rom r0
  let nxt := (r0 + 1) % 4
  if ins.jnz then ⟨if r1 != 0 then ins.imm % 4 else nxt, r1, c0, c4⟩
  else if ins.mem then
    if ins.op then (if ins.imm % 2 == 0 then ⟨nxt, r1, r1, c4⟩ else ⟨nxt, r1, c0, r1⟩)
    else ⟨nxt, if ins.imm % 2 == 0 then c0 else c4, c0, c4⟩
  else if ins.op then ⟨nxt, (r1 + (ins.imm % 4)) % 4, c0, c4⟩
  else ⟨nxt, (Nat.xor r1 (ins.imm % 4)) % 4, c0, c4⟩

theorem lumina_to_waveguide_step_simulation_sound :
    ∀ (rom : Nat → Instr5) (runEn : Bool) (s : SoCState),
      execWaveguideLowered rom runEn (encodeSoC s) = encodeSoC (stepLuminaSoC rom runEn s) ∧
      decodeWG (execWaveguideLowered rom runEn (encodeSoC s)) = stepLuminaSoC rom runEn s := by
  intro rom runEn s
  cases runEn
  · simp [execWaveguideLowered, encodeSoC, decodeWG, stepLuminaSoC]
  · simp only [execWaveguideLowered, encodeSoC, decodeWG, stepLuminaSoC, Nat.mod_mod]
    generalize rom (s.pc % 4) = ins
    cases ins with
    | mk mem op imm jnz =>
      cases jnz
      · cases mem
        · cases op
          · simp
          · simp
        · cases op
          · cases (imm % 2 == 0) <;> simp
          · cases (imm % 2 == 0) <;> simp
      · cases ((s.acc % 4) != 0) <;> simp

theorem lumina_to_waveguide_step_simulation_witness :
    ∃ (rom : Nat → Instr5) (s0 : SoCState),
      decodeWG (execWaveguideLowered rom true (encodeSoC s0)) = stepLuminaSoC rom true s0 ∧
      (stepLuminaSoC rom true s0).m1 = 3 := by
  refine ⟨fun _ => ⟨true, true, 1, false⟩, ⟨0, 3, 0, 0⟩, ?_⟩
  constructor
  · exact (lumina_to_waveguide_step_simulation_sound (fun _ => ⟨true, true, 1, false⟩) true ⟨0, 3, 0, 0⟩).2
  · decide

end AMB.Bridge.LuminaToWaveguideCompiler

namespace AMB.Bridge.WaveguideMemoryAliasDisambiguation

def rangesOverlap (s1 e1 s2 e2 : Nat) : Bool :=
  decide (s1 ≤ e2 ∧ s2 ≤ e1)

def strided4Overlap (slot1 slot2 : Nat) : Bool :=
  rangesOverlap (slot1 * 4) (slot1 * 4 + 3) (slot2 * 4) (slot2 * 4 + 3)

def memStore (m : Nat → Nat) (addr val : Nat) : Nat → Nat :=
  fun a => if a = addr then val else m a

theorem word_strided_no_alias_and_store_commute_sound :
    ∀ (m : Nat → Nat) (slot1 slot2 v1 v2 a : Nat),
      rangesOverlap 0 3 1 4 = true ∧
      (slot1 ≠ slot2 → strided4Overlap slot1 slot2 = false) ∧
      (slot1 ≠ slot2 → (memStore m (slot1 * 4) v1) (slot2 * 4) = m (slot2 * 4)) ∧
      (slot1 ≠ slot2 → memStore (memStore m (slot1 * 4) v1) (slot2 * 4) v2 a = memStore (memStore m (slot2 * 4) v2) (slot1 * 4) v1 a) := by
  intro m slot1 slot2 v1 v2 a
  refine ⟨by decide, ?_, ?_, ?_⟩
  · intro hne
    unfold strided4Overlap rangesOverlap
    rw [decide_eq_false_iff_not]
    omega
  · intro hne
    unfold memStore
    have hne4 : slot2 * 4 ≠ slot1 * 4 := by omega
    simp [hne4]
  · intro hne
    unfold memStore
    by_cases h1 : a = slot2 * 4
    · subst h1
      have hne4 : slot2 * 4 ≠ slot1 * 4 := by omega
      simp [hne4]
    · by_cases h2 : a = slot1 * 4
      · subst h2
        have hne4 : slot1 * 4 ≠ slot2 * 4 := by omega
        simp [hne4]
      · simp [h1, h2]

theorem word_strided_no_alias_and_store_commute_witness :
    ∃ (s1 s2 : Nat), s1 ≠ s2 ∧ rangesOverlap s1 (s1 + 3) s2 (s2 + 3) = true ∧ strided4Overlap s1 s2 = false :=
  ⟨0, 1, by decide, by decide, by decide⟩

end AMB.Bridge.WaveguideMemoryAliasDisambiguation
