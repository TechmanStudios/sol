"""Classical (pure_wave=False) HEAD Lumina/Logos Compiler & Sequencer Backend (C153-C178 exact parity)."""
from __future__ import annotations
from typing import Any, Dict, List, Optional
from hybrid_subsystem_framework import Instruction

class ClassicalLogosCompiler:
    """
    Logos Compiler (Level 6):
    Compiles symbolic variables, control loops, and equations into register-allocated micro-instructions.
    Uses iterative data-flow analysis to optimize register reuse across jumps and labels.
    """
    def __init__(self):
        # Register map: maps physical registers to active variables
        self.register_map = {'A': None, 'B': None, 'C': None, 'D': None}
        # Variable sources: maps variable name to source semantic basin
        self.var_sources = {}
        # Variable destinations: maps variable name to output semantic basin
        self.var_destinations = {}
        # Live out sets for each statement index
        self.live_out = []

    def _compute_liveness(self, statements: list):
        """Computes live-in and live-out variable sets for each statement using iterative data-flow analysis."""
        # Step 1: Find all label statement indices
        label_indices = {}
        for idx, stmt in enumerate(statements):
            if stmt[0] == "LABEL":
                label_indices[stmt[1]] = idx
                
        # Step 2: Build successors list
        successors = [[] for _ in range(len(statements))]
        for idx, stmt in enumerate(statements):
            op_type = stmt[0]
            if op_type == "JUMP":
                target = stmt[1]
                if target in label_indices:
                    successors[idx].append(label_indices[target])
            elif op_type == "JUMP_IF_ACTIVE":
                target = stmt[2]
                if target in label_indices:
                    successors[idx].append(label_indices[target])
                if idx + 1 < len(statements):
                    successors[idx].append(idx + 1)
            elif op_type == "RETURN" or op_type == "RET":
                # Ends execution of this block
                pass
            else:
                if idx + 1 < len(statements):
                    successors[idx].append(idx + 1)
                    
        # Step 3: Define uses and defs for each statement
        use = [set() for _ in range(len(statements))]
        defn = [set() for _ in range(len(statements))]
        for idx, stmt in enumerate(statements):
            op_type = stmt[0]
            if op_type == "OP":
                dest_var, _, src1, src2 = stmt[1], stmt[2], stmt[3], stmt[4]
                use[idx].add(src1)
                use[idx].add(src2)
                defn[idx].add(dest_var)
            elif op_type == "STORE":
                src_var = stmt[1]
                use[idx].add(src_var)
            elif op_type == "LOAD":
                dest_var = stmt[1]
                defn[idx].add(dest_var)
            elif op_type == "COND_ASSIGN":
                dest_var, cond_var, true_var, false_var = stmt[1], stmt[2], stmt[3], stmt[4]
                use[idx].add(cond_var)
                use[idx].add(true_var)
                use[idx].add(false_var)
                defn[idx].add(dest_var)
            elif op_type == "LOAD_INDIRECT":
                dest_var, _, addr_var = stmt[1], stmt[2], stmt[3]
                if isinstance(addr_var, (list, tuple)):
                    for v in addr_var:
                        use[idx].add(v)
                else:
                    use[idx].add(addr_var)
                defn[idx].add(dest_var)
            elif op_type == "STORE_INDIRECT":
                src_var, _, addr_var = stmt[1], stmt[2], stmt[3]
                use[idx].add(src_var)
                if isinstance(addr_var, (list, tuple)):
                    for v in addr_var:
                        use[idx].add(v)
                else:
                    use[idx].add(addr_var)
            elif op_type == "JUMP_IF_ACTIVE":
                cond_var = stmt[1]
                use[idx].add(cond_var)
            elif op_type == "CLEAR_VAR":
                var = stmt[1]
                defn[idx].add(var)

        # Step 4: Iterative data flow analysis
        live_in = [set() for _ in range(len(statements))]
        live_out = [set() for _ in range(len(statements))]
        
        changed = True
        while changed:
            changed = False
            for idx in reversed(range(len(statements))):
                # live_out[idx] = union of live_in of all successors
                new_live_out = set()
                for succ in successors[idx]:
                    new_live_out.update(live_in[succ])
                
                if new_live_out != live_out[idx]:
                    live_out[idx] = new_live_out
                    changed = True
                    
                # live_in[idx] = use[idx] U (live_out[idx] \ defn[idx])
                new_live_in = use[idx].union(live_out[idx].difference(defn[idx]))
                if new_live_in != live_in[idx]:
                    live_in[idx] = new_live_in
                    changed = True
                    
        self.live_out = live_out

    def _is_live(self, var: str, current_idx: int) -> bool:
        """Determines if a variable is live at statement current_idx (either live after, or used by it)."""
        if current_idx < len(self.live_out):
            return var in self.live_out[current_idx] or var in self.stmt_inputs[current_idx]
        return False

    def _find_free_register(
        self,
        current_idx: int,
        statements: list,
        exclude_reg: Optional[str] = None,
        exclude_regs: Optional[set[str]] = None,
    ) -> Optional[str]:
        """Finds an empty register, or one holding a non-live variable, excluding excluded registers."""
        excluded: set[str] = set(exclude_regs or ())
        if exclude_reg:
            excluded.add(exclude_reg)
        # Prefer empty registers
        for reg in ['C', 'D', 'A', 'B']:
            if reg not in excluded and self.register_map[reg] is None:
                return reg
        # Fallback to non-live variables
        for reg in ['C', 'D', 'A', 'B']:
            if reg not in excluded:
                v = self.register_map[reg]
                if v and not self._is_live(v, current_idx):
                    return reg
        return None

    def _allocate_to_register(
        self,
        var: str,
        target_reg: str,
        idx: int,
        statements: list,
        program: list,
        pinned_regs: Optional[set[str]] = None,
    ) -> str:
        """Ensures that var is loaded in target_reg, evacuating target_reg without clobbering pinned_regs."""
        pinned = set(pinned_regs or ())
        if self.register_map.get(target_reg) == var:
            return target_reg
        current_reg = next((r for r, v in self.register_map.items() if v == var), None)
        if current_reg == target_reg:
            return target_reg

        # target_reg needs to be freed if it holds a live variable
        val_in_target = self.register_map[target_reg]
        if val_in_target and self._is_live(val_in_target, idx):
            evac_excluded = pinned | {target_reg} | ({current_reg} if current_reg else set())
            free_reg = self._find_free_register(idx, statements, exclude_regs=evac_excluded)
            if free_reg:
                program.append(Instruction("COPY", [target_reg, free_reg]))
                self.register_map[free_reg] = val_in_target
                self.register_map[target_reg] = None
            else:
                spill_basin = self.var_destinations.get(val_in_target) or self.var_sources.get(val_in_target)
                if spill_basin:
                    program.append(Instruction("STORE", [target_reg, spill_basin]))
                    self.register_map[target_reg] = None
                else:
                    raise RuntimeError(
                        f"Register spill failed at stmt {idx}: {statements[idx]} | "
                        f"No free register to save {val_in_target} | Register Map: {self.register_map} | "
                        f"Live Out: {self.live_out[idx]}"
                    )

        # Now target_reg is free. Load or copy var into it.
        if current_reg:
            program.append(Instruction("COPY", [current_reg, target_reg]))
            if current_reg in pinned:
                # Preserve pinned source register mapping for active multi-operand staging
                self.register_map[target_reg] = var
                return target_reg
            self.register_map[current_reg] = None
        else:
            basin = self.var_sources.get(var)
            if not basin:
                raise ValueError(f"Unknown variable source for {var}")
            program.append(Instruction("LOAD", [target_reg, basin]))

        self._set_register_var(target_reg, var)
        return target_reg

    def _spill_all_registers(self, idx: int, statements: list, program: list):
        """Spills all currently mapped variables to their memory basins and clears the register map."""
        for reg in ['A', 'B', 'C', 'D']:
            var = self.register_map[reg]
            if var is not None:
                if self._is_live(var, idx):
                    spill_basin = self.var_destinations.get(var) or self.var_sources.get(var)
                    if spill_basin:
                        program.append(Instruction("STORE", [reg, spill_basin]))
                    else:
                        raise RuntimeError(f"Register spill failed during boundary sync for variable '{var}' (not in inputs or outputs maps) at statement {idx}: {statements[idx]}")
                program.append(Instruction("CLEAR", [reg]))
                self.register_map[reg] = None

    def _set_register_var(self, dest_reg: str, dest_var: str):
        """Maps dest_var to dest_reg, ensuring no other register still maps to dest_var."""
        for r, v in list(self.register_map.items()):
            if v == dest_var and r != dest_reg:
                self.register_map[r] = None
        self.register_map[dest_reg] = dest_var

    def compile(self, inputs: dict[str, str], outputs: dict[str, str], statements: list[tuple], subroutines: dict[str, dict] = None) -> list[Instruction]:
        """
        Compiles a high-level list of statements into Level 5/6 instructions.
        """
        self.register_map = {'A': None, 'B': None, 'C': None, 'D': None}
        self.var_sources = inputs.copy()
        self.var_destinations = outputs.copy()
        
        # Precompute input operands for each statement
        self.stmt_inputs = []
        for stmt in statements:
            inputs_set = set()
            op_type = stmt[0]
            if op_type == "OP":
                inputs_set.add(stmt[3])
                inputs_set.add(stmt[4])
            elif op_type == "COND_ASSIGN":
                inputs_set.add(stmt[2])
                inputs_set.add(stmt[3])
                inputs_set.add(stmt[4])
            elif op_type == "STORE":
                inputs_set.add(stmt[1])
            elif op_type == "STORE_INDIRECT":
                inputs_set.add(stmt[1])
                addr = stmt[3]
                if isinstance(addr, (list, tuple)):
                    inputs_set.update(addr)
                else:
                    inputs_set.add(addr)
            elif op_type == "LOAD_INDIRECT":
                addr = stmt[3]
                if isinstance(addr, (list, tuple)):
                    inputs_set.update(addr)
                else:
                    inputs_set.add(addr)
            elif op_type == "JUMP_IF_ACTIVE":
                inputs_set.add(stmt[1])
            self.stmt_inputs.append(inputs_set)
            
        # Precompute CFG-aware liveness sets
        self._compute_liveness(statements)
        
        program = []
        
        for idx, stmt in enumerate(statements):
            print(f"DEBUG: Stmt {idx}: {stmt} | Reg Map Before: {self.register_map}")
            op_type = stmt[0]
            
            if op_type == "OP":
                dest_var, op_name, src1, src2 = stmt[1], stmt[2], stmt[3], stmt[4]
                aliased_b_dup = False
                not_src_reg = 'A'

                if op_name == "NOT":
                    if self.register_map.get('A') == src1:
                        not_src_reg = 'A'
                    elif self.register_map.get('B') == src1:
                        not_src_reg = 'B'
                    else:
                        self._allocate_to_register(src1, 'A', idx, statements, program)
                        not_src_reg = 'A'
                    pinned_op_regs = {not_src_reg}
                else:
                    self._allocate_to_register(src1, 'A', idx, statements, program)
                    aliased_b_dup = (src1 == src2)
                    self._allocate_to_register(src2, 'B', idx, statements, program, pinned_regs={'A'})
                    pinned_op_regs = {'A', 'B'}

                # 3. Find a destination register for the output (C or D preferred, but dynamic if busy)
                dest_reg = 'C' if op_name not in ("AND", "AND_MS") else 'D'
                if self.register_map[dest_reg] and self._is_live(self.register_map[dest_reg], idx):
                    dying_vars = set()
                    if src1 and not self._is_live(src1, idx):
                        dying_vars.add(src1)
                    if op_name != "NOT" and src2 and not self._is_live(src2, idx):
                        dying_vars.add(src2)

                    candidate_regs = ['C', 'D'] if dest_reg == 'C' else ['D', 'C']

                    def get_reg_cost(r):
                        v = self.register_map[r]
                        if r in pinned_op_regs and v and v in self.live_out[idx]:
                            return 100
                        if v is None:
                            return 0
                        if v in dying_vars:
                            return 1
                        if not self._is_live(v, idx):
                            return 2
                        if self.var_destinations.get(v) or self.var_sources.get(v):
                            return 3
                        return 4

                    dest_reg = min(candidate_regs, key=get_reg_cost)

                # Evacuate dest_reg if live AFTER statement, strictly excluding pinned operand registers!
                val_in_dest = self.register_map[dest_reg]
                if val_in_dest and val_in_dest in self.live_out[idx]:
                    other_reg = next(
                        (r for r, v in self.register_map.items() if r != dest_reg and v == val_in_dest),
                        None,
                    )
                    if other_reg is None:
                        free_reg = self._find_free_register(
                            idx, statements, exclude_regs=pinned_op_regs | {dest_reg}
                        )
                        if free_reg:
                            program.append(Instruction("COPY", [dest_reg, free_reg]))
                            self.register_map[free_reg] = val_in_dest
                            self.register_map[dest_reg] = None
                        else:
                            spill_basin = self.var_destinations.get(val_in_dest) or self.var_sources.get(val_in_dest)
                            if spill_basin:
                                program.append(Instruction("STORE", [dest_reg, spill_basin]))
                                self.register_map[dest_reg] = None
                            else:
                                raise RuntimeError(f"Register spill failed: No free register to save {val_in_dest}")

                if val_in_dest:
                    program.append(Instruction("CLEAR", [dest_reg]))

                if op_name == "NOT" and not_src_reg == 'B':
                    program.append(Instruction("NOT", [dest_reg, 'B']))
                else:
                    program.append(Instruction(op_name, [dest_reg]))

                if aliased_b_dup and dest_reg != 'B' and self.register_map.get('B') == src1:
                    program.append(Instruction("CLEAR", ['B']))
                    self.register_map['B'] = None

                self._set_register_var(dest_reg, dest_var)
                
            elif op_type == "STORE":
                src_var, dest_basin = stmt[1], stmt[2]
                reg_src = next((r for r, v in self.register_map.items() if v == src_var), None)
                if not reg_src:
                    # Automatically load from source basin if defined in inputs
                    basin = self.var_sources.get(src_var)
                    if not basin:
                        raise ValueError(f"Cannot store variable {src_var}: Not loaded in any register and no input source defined")
                    
                    reg_src = self._find_free_register(idx, statements) or 'C'
                    # Ensure reg_src is evacuated
                    val_in_reg = self.register_map[reg_src]
                    if val_in_reg and self._is_live(val_in_reg, idx):
                        free_reg = self._find_free_register(idx, statements)
                        if free_reg:
                            program.append(Instruction("COPY", [reg_src, free_reg]))
                            self.register_map[free_reg] = val_in_reg
                            self.register_map[reg_src] = None
                        else:
                            spill_basin = self.var_destinations.get(val_in_reg) or self.var_sources.get(val_in_reg)
                            if spill_basin:
                                program.append(Instruction("STORE", [reg_src, spill_basin]))
                                self.register_map[reg_src] = None
                            else:
                                raise RuntimeError(f"Register spill failed: No free register to save {val_in_reg}")
                    program.append(Instruction("LOAD", [reg_src, basin]))
                    self.register_map[reg_src] = src_var
                
                program.append(Instruction("STORE", [reg_src, dest_basin]))
                
                # If variable is no longer live, clear it
                if not self._is_live(src_var, idx):
                    program.append(Instruction("CLEAR", [reg_src]))
                    self.register_map[reg_src] = None
                    
            elif op_type == "LOAD":
                dest_var, source_basin = stmt[1], stmt[2]
                candidate_regs = ['C', 'D', 'A', 'B']
                def get_reg_cost(r):
                    v = self.register_map[r]
                    if v is None:
                        return 0
                    if not self._is_live(v, idx):
                        return 1
                    if self.var_destinations.get(v) or self.var_sources.get(v):
                        return 2
                    return 3
                dest_reg = min(candidate_regs, key=get_reg_cost)
                val_in_dest = self.register_map[dest_reg]
                if val_in_dest and val_in_dest in self.live_out[idx]:
                    other_reg = next((r for r, v in self.register_map.items() if r != dest_reg and v == val_in_dest), None)
                    if other_reg is None:
                        free_reg = self._find_free_register(idx, statements)
                        if free_reg:
                            program.append(Instruction("COPY", [dest_reg, free_reg]))
                            self.register_map[free_reg] = val_in_dest
                            self.register_map[dest_reg] = None
                        else:
                            spill_basin = self.var_destinations.get(val_in_dest) or self.var_sources.get(val_in_dest)
                            if spill_basin:
                                program.append(Instruction("STORE", [dest_reg, spill_basin]))
                                self.register_map[dest_reg] = None
                            else:
                                raise RuntimeError(f"Register spill failed: No free register to save {val_in_dest}")
                program.append(Instruction("LOAD", [dest_reg, source_basin]))
                self._set_register_var(dest_reg, dest_var)
                
            elif op_type == "CALL_SUB":
                sub_name = stmt[1]
                program.append(Instruction("CALL", [sub_name]))
                
            elif op_type == "RETURN" or op_type == "RET":
                program.append(Instruction("RET", []))
                
            elif op_type == "COND_ASSIGN":
                dest_var, cond_var, true_var, false_var = stmt[1], stmt[2], stmt[3], stmt[4]
                
                # Allocate inputs to registers A, B, C respectively
                self._allocate_to_register(cond_var, 'A', idx, statements, program)
                self._allocate_to_register(true_var, 'B', idx, statements, program)
                self._allocate_to_register(false_var, 'C', idx, statements, program)
                
                # Find destination register D
                dest_reg = 'D'
                val_in_dest = self.register_map[dest_reg]
                if val_in_dest and val_in_dest in self.live_out[idx]:
                    other_reg = next((r for r, v in self.register_map.items() if r != dest_reg and v == val_in_dest), None)
                    if other_reg is None:
                        free_reg = self._find_free_register(idx, statements)
                        if free_reg:
                            program.append(Instruction("COPY", [dest_reg, free_reg]))
                            self.register_map[free_reg] = val_in_dest
                            self.register_map[dest_reg] = None
                        else:
                            spill_basin = self.var_destinations.get(val_in_dest) or self.var_sources.get(val_in_dest)
                            if spill_basin:
                                program.append(Instruction("STORE", [dest_reg, spill_basin]))
                                self.register_map[dest_reg] = None
                            else:
                                raise RuntimeError(f"Register spill failed: No free register to save {val_in_dest}")
                
                # Emit COPY false_var -> dest_reg
                program.append(Instruction("COPY", ['C', dest_reg]))
                # Emit CMOVE dest_reg, true_var, cond_var (which are B and A respectively)
                program.append(Instruction("CMOVE", [dest_reg, 'B', 'A']))
                
                self._set_register_var(dest_reg, dest_var)
                
            elif op_type == "LOAD_INDIRECT":
                dest_var, array_prefix, addr_var = stmt[1], stmt[2], stmt[3]
                
                # Allocate address register(s)
                if isinstance(addr_var, (list, tuple)):
                    # 2-bit pointer addressing: allocate MSB to C, LSB to D
                    self._allocate_to_register(addr_var[0], 'C', idx, statements, program)
                    self._allocate_to_register(addr_var[1], 'D', idx, statements, program)
                    reg_addr = ['C', 'D']
                else:
                    self._allocate_to_register(addr_var, 'D', idx, statements, program)
                    reg_addr = 'D'
                    
                # Allocate destination register (A or B preferred if 2-bit, or A/B/C if 1-bit)
                forbidden_regs = reg_addr if isinstance(reg_addr, list) else [reg_addr]
                candidate_regs = [r for r in ['A', 'B', 'C', 'D'] if r not in forbidden_regs]
                def get_reg_cost(r):
                    v = self.register_map[r]
                    if v is None:
                        return 0
                    if not self._is_live(v, idx):
                        return 1
                    if self.var_destinations.get(v) or self.var_sources.get(v):
                        return 2
                    return 3
                dest_reg = min(candidate_regs, key=get_reg_cost)

                val_in_dest = self.register_map[dest_reg]
                if val_in_dest and val_in_dest in self.live_out[idx]:
                    other_reg = next((r for r, v in self.register_map.items() if r != dest_reg and v == val_in_dest), None)
                    if other_reg is None:
                        free_reg = self._find_free_register(idx, statements)
                        if free_reg:
                            program.append(Instruction("COPY", [dest_reg, free_reg]))
                            self.register_map[free_reg] = val_in_dest
                            self.register_map[dest_reg] = None
                        else:
                            spill_basin = self.var_destinations.get(val_in_dest) or self.var_sources.get(val_in_dest)
                            if spill_basin:
                                program.append(Instruction("STORE", [dest_reg, spill_basin]))
                                self.register_map[dest_reg] = None
                            else:
                                raise RuntimeError(f"Register spill failed: No free register to save {val_in_dest}")
                
                program.append(Instruction("LOAD_INDIRECT", [dest_reg, array_prefix, reg_addr]))
                self._set_register_var(dest_reg, dest_var)
                
            elif op_type == "STORE_INDIRECT":
                src_var, array_prefix, addr_var = stmt[1], stmt[2], stmt[3]
                
                # Locate src_var register
                reg_src = next((r for r, v in self.register_map.items() if v == src_var), None)
                if not reg_src:
                    raise ValueError(f"Cannot store variable {src_var}: Not loaded in any register")
                    
                # Ensure src_var is not in any register that will be used by addr_var
                forbidden_regs = ['C', 'D'] if isinstance(addr_var, (list, tuple)) else ['D']
                if reg_src in forbidden_regs:
                    safe_regs = [r for r in ['A', 'B', 'C'] if r not in forbidden_regs]
                    target_reg = None
                    for r in safe_regs:
                        if self.register_map[r] is None:
                            target_reg = r
                            break
                    if not target_reg:
                        for r in safe_regs:
                            if not self._is_live(self.register_map[r] or "", idx):
                                target_reg = r
                                break
                    if not target_reg:
                        target_reg = safe_regs[0]
                    self._allocate_to_register(src_var, target_reg, idx, statements, program)
                    reg_src = target_reg

                # Allocate address register(s)
                if isinstance(addr_var, (list, tuple)):
                    self._allocate_to_register(addr_var[0], 'C', idx, statements, program)
                    self._allocate_to_register(addr_var[1], 'D', idx, statements, program)
                    reg_src = next((r for r, v in self.register_map.items() if v == src_var), None)
                    reg_addr = ['C', 'D']
                else:
                    self._allocate_to_register(addr_var, 'D', idx, statements, program)
                    reg_src = next((r for r, v in self.register_map.items() if v == src_var), None)
                    reg_addr = 'D'
                    
                program.append(Instruction("STORE_INDIRECT", [reg_src, array_prefix, reg_addr]))
                
                # If variable is no longer live, clear it
                if reg_src is not None and not self._is_live(src_var, idx):
                    program.append(Instruction("CLEAR", [reg_src]))
                    self.register_map[reg_src] = None

            elif op_type == "LABEL":
                self._spill_all_registers(idx, statements, program)
                label_name = stmt[1]
                program.append(Instruction("LABEL", [label_name]))

            elif op_type == "JUMP":
                self._spill_all_registers(idx, statements, program)
                label_name = stmt[1]
                program.append(Instruction("JUMP", [label_name]))

            elif op_type == "JUMP_IF_ACTIVE":
                cond_var, label_name = stmt[1], stmt[2]
                reg_cond = next((r for r, v in self.register_map.items() if v == cond_var), None)
                if not reg_cond:
                    reg_cond = self._allocate_to_register(cond_var, 'A', idx, statements, program)
                
                # Spill/clear all registers except reg_cond
                for reg in ['A', 'B', 'C', 'D']:
                    if reg != reg_cond:
                        var = self.register_map[reg]
                        if var is not None:
                            if self._is_live(var, idx):
                                spill_basin = self.var_destinations.get(var) or self.var_sources.get(var)
                                if spill_basin:
                                    program.append(Instruction("STORE", [reg, spill_basin]))
                                else:
                                    raise RuntimeError(f"Register spill failed during boundary sync for variable '{var}' (not in inputs or outputs maps) at statement {idx}: {statements[idx]}")
                            program.append(Instruction("CLEAR", [reg]))
                            self.register_map[reg] = None
                
                program.append(Instruction("JUMP_IF_ACTIVE", [reg_cond, label_name]))
                
                # Clear the condition register as well so the fall-through starts clean
                var = self.register_map[reg_cond]
                if var is not None:
                    if self._is_live(var, idx):
                        spill_basin = self.var_destinations.get(var) or self.var_sources.get(var)
                        if spill_basin:
                            program.append(Instruction("STORE", [reg_cond, spill_basin]))
                    program.append(Instruction("CLEAR", [reg_cond]))
                    self.register_map[reg_cond] = None

            elif op_type == "CLEAR_VAR":
                var_name = stmt[1]
                reg_var = next((r for r, v in self.register_map.items() if v == var_name), None)
                if not reg_var:
                    # Allocate a free register for it
                    reg_var = self._find_free_register(idx, statements) or 'C'
                    # Ensure reg_var is evacuated
                    val_in_reg = self.register_map[reg_var]
                    if val_in_reg and self._is_live(val_in_reg, idx):
                        free_reg = self._find_free_register(idx, statements)
                        if free_reg:
                            program.append(Instruction("COPY", [reg_var, free_reg]))
                            self.register_map[free_reg] = val_in_reg
                            self.register_map[reg_var] = None
                        else:
                            spill_basin = self.var_destinations.get(val_in_reg) or self.var_sources.get(val_in_reg)
                            if spill_basin:
                                program.append(Instruction("STORE", [reg_var, spill_basin]))
                                self.register_map[reg_var] = None
                            else:
                                raise RuntimeError(f"Register spill failed: No free register to save {val_in_reg}")
                
                # Emit CLEAR and map the variable to this register
                program.append(Instruction("CLEAR", [reg_var]))
                # If the variable is still live after this statement, keep it in the register map
                if self._is_live(var_name, idx):
                    self.register_map[reg_var] = var_name
        # Guarantee all registers collapse to -1 cleanly at program termination
        program.append(Instruction("CLEAR", ["A"]))
        program.append(Instruction("CLEAR", ["B"]))
        program.append(Instruction("CLEAR", ["C"]))
        program.append(Instruction("CLEAR", ["D"]))
        
        if subroutines:
            program.append(Instruction("JUMP", ["L_COMPILER_EXIT"]))
            for sub_name, sub_def in subroutines.items():
                sub_compiler = LogosCompiler()
                sub_insts = sub_compiler.compile(
                    sub_def.get("inputs", {}),
                    sub_def.get("outputs", {}),
                    sub_def.get("statements", [])
                )
                program.append(Instruction("LABEL", [sub_name]))
                program.extend(sub_insts)
                if not sub_insts or sub_insts[-1].op.upper() not in ("RET", "RETURN"):
                    program.append(Instruction("RET", []))
            program.append(Instruction("LABEL", ["L_COMPILER_EXIT"]))
        
        return program

class ClassicalLuminaLogosCompiler(ClassicalLogosCompiler):
    """
    Extended Logos Compiler supporting Lumina analog/verification instructions
    which pass through register-allocation safely.
    """
    def _spill_all_registers(self, idx: int, statements: list, program: list):
        """Spills all live hardware registers cleanly across control-flow labels/jumps."""
        for reg in ['A', 'B', 'C', 'D']:
            var = self.register_map[reg]
            if var is not None:
                if self._is_live(var, idx):
                    spill_basin = self._get_or_create_spill_basin(var)
                    if spill_basin is not None:
                        program.append(Instruction("STORE", [reg, spill_basin]))
                program.append(Instruction("CLEAR", [reg]))
                self.register_map[reg] = None

    def _get_or_create_spill_basin(self, var: str) -> Optional[str]:
        """
        Return an isolated physical spill basin without ever mutating read-only input basins.
        If `var` is an unmodified read-only input (`var in var_sources and var not in assigned_vars`),
        its value already resides in `var_sources[var]`, so no `STORE` or extra basin is needed!
        """
        if var in self.var_destinations:
            return self.var_destinations[var]
        if var in self.var_sources and var not in self.assigned_vars:
            return None
        return self.spill_overrides.setdefault(var, f"Basin_spill_{var}")

    def _resolve_reload_basin(self, var: str) -> Optional[str]:
        return self.spill_overrides.get(var) or self.var_sources.get(var) or self.var_destinations.get(var)

    def _allocate_to_register(
        self,
        var: str,
        target_reg: str,
        idx: int,
        statements: list,
        program: list,
        pinned_regs: Optional[set[str]] = None,
    ) -> str:
        """Ensures that var is loaded in target_reg, evacuating target_reg without clobbering pinned_regs."""
        pinned = set(pinned_regs or ())
        if self.register_map.get(target_reg) == var:
            return target_reg
        current_reg = next((r for r, v in self.register_map.items() if v == var), None)
        if current_reg == target_reg:
            return target_reg

        val_in_target = self.register_map[target_reg]
        if val_in_target and self._is_live(val_in_target, idx):
            evac_excluded = pinned | {target_reg} | ({current_reg} if current_reg else set())
            free_reg = self._find_free_register(idx, statements, exclude_regs=evac_excluded)
            if free_reg:
                program.append(Instruction("COPY", [target_reg, free_reg]))
                self.register_map[free_reg] = val_in_target
                self.register_map[target_reg] = None
            else:
                spill_basin = self._get_or_create_spill_basin(val_in_target)
                if spill_basin is not None:
                    program.append(Instruction("STORE", [target_reg, spill_basin]))
                self.register_map[target_reg] = None

        if current_reg:
            program.append(Instruction("COPY", [current_reg, target_reg]))
            if current_reg in pinned:
                self.register_map[target_reg] = var
                return target_reg
            self.register_map[current_reg] = None
        else:
            basin = self._resolve_reload_basin(var)
            if not basin:
                raise ValueError(f"Unknown variable source for {var}")
            program.append(Instruction("LOAD", [target_reg, basin]))

        self._set_register_var(target_reg, var)
        return target_reg

    def compile(self, inputs: dict[str, str], outputs: dict[str, str], statements: list[tuple], subroutines: dict[str, dict] = None) -> list[Instruction]:
        self.register_map = {'A': None, 'B': None, 'C': None, 'D': None}
        self.var_sources = inputs.copy()
        self.var_destinations = outputs.copy()
        self.spill_overrides: dict[str, str] = {}
        self.assigned_vars: set[str] = {
            stmt[1]
            for stmt in statements
            if stmt and stmt[0] in ("OP", "COND_ASSIGN", "LOAD", "LOAD_INDIRECT") and len(stmt) > 1
        }
        
        # Precompute input operands for each statement
        self.stmt_inputs = []
        for stmt in statements:
            inputs_set = set()
            op_type = stmt[0]
            if op_type == "OP":
                inputs_set.add(stmt[3])
                inputs_set.add(stmt[4])
            elif op_type == "COND_ASSIGN":
                inputs_set.add(stmt[2])
                inputs_set.add(stmt[3])
                inputs_set.add(stmt[4])
            elif op_type == "STORE":
                inputs_set.add(stmt[1])
            elif op_type == "STORE_INDIRECT":
                inputs_set.add(stmt[1])
                addr = stmt[3]
                if isinstance(addr, (list, tuple)):
                    inputs_set.update(addr)
                else:
                    inputs_set.add(addr)
            elif op_type == "LOAD_INDIRECT":
                addr = stmt[3]
                if isinstance(addr, (list, tuple)):
                    inputs_set.update(addr)
                else:
                    inputs_set.add(addr)
            elif op_type == "JUMP_IF_ACTIVE":
                inputs_set.add(stmt[1])
            self.stmt_inputs.append(inputs_set)
            
        # Precompute CFG-aware liveness sets
        self._compute_liveness(statements)
        
        program = []
        
        for idx, stmt in enumerate(statements):
            op_type = stmt[0]
            
            if op_type == "NUDGE":
                program.append(Instruction("NUDGE", [stmt[1], stmt[2]]))
            elif op_type == "SETTLE":
                program.append(Instruction("SETTLE", [stmt[1]]))
            elif op_type == "ASSERT_MASS":
                program.append(Instruction("ASSERT_MASS", [stmt[1], stmt[2]]))
            elif op_type == "OP":
                dest_var, op_name, src1, src2 = stmt[1], stmt[2], stmt[3], stmt[4]
                aliased_b_dup = False
                not_src_reg = 'A'

                # Unary NOT reads `not_src_reg` ('A', or 'B' in-place) without clobbering 'B'
                # (Verified by `AMB.SOL.sol_thm_pinned_unary_not_sound`)
                if op_name == "NOT":
                    if self.register_map.get('A') == src1:
                        not_src_reg = 'A'
                    elif self.register_map.get('B') == src1:
                        not_src_reg = 'B'
                    else:
                        self._allocate_to_register(src1, 'A', idx, statements, program)
                        not_src_reg = 'A'
                    pinned_op_regs = {not_src_reg}
                else:
                    # Binary ALU gate: pin 'A' while staging 'B' (Verified by `AMB.SOL.sol_thm_pinned_binary_aliased_op_sound`)
                    self._allocate_to_register(src1, 'A', idx, statements, program)
                    aliased_b_dup = (src1 == src2)
                    self._allocate_to_register(src2, 'B', idx, statements, program, pinned_regs={'A'})
                    pinned_op_regs = {'A', 'B'}

                dest_reg = 'C' if op_name not in ("AND", "AND_MS") else 'D'
                if self.register_map[dest_reg] and self._is_live(self.register_map[dest_reg], idx):
                    dying_vars = set()
                    if src1 and not self._is_live(src1, idx):
                        dying_vars.add(src1)
                    if op_name != "NOT" and src2 and not self._is_live(src2, idx):
                        dying_vars.add(src2)

                    candidate_regs = ['C', 'D'] if dest_reg == 'C' else ['D', 'C']

                    def get_reg_cost(r):
                        v = self.register_map[r]
                        if r in pinned_op_regs and v and v in self.live_out[idx]:
                            return 100
                        if v is None:
                            return 0
                        if v in dying_vars:
                            return 1
                        if not self._is_live(v, idx):
                            return 2
                        if self.var_destinations.get(v) or self.var_sources.get(v):
                            return 3
                        return 4

                    dest_reg = min(candidate_regs, key=get_reg_cost)

                val_in_dest = self.register_map[dest_reg]
                if val_in_dest and val_in_dest in self.live_out[idx]:
                    other_reg = next(
                        (r for r, v in self.register_map.items() if r != dest_reg and v == val_in_dest),
                        None,
                    )
                    if other_reg is None:
                        free_reg = self._find_free_register(
                            idx, statements, exclude_regs=pinned_op_regs | {dest_reg}
                        )
                        if free_reg:
                            program.append(Instruction("COPY", [dest_reg, free_reg]))
                            self.register_map[free_reg] = val_in_dest
                            self.register_map[dest_reg] = None
                        else:
                            spill_basin = self._get_or_create_spill_basin(val_in_dest)
                            if spill_basin is not None:
                                program.append(Instruction("STORE", [dest_reg, spill_basin]))
                            self.register_map[dest_reg] = None

                if val_in_dest:
                    program.append(Instruction("CLEAR", [dest_reg]))

                if op_name == "NOT" and not_src_reg == 'B':
                    program.append(Instruction("NOT", [dest_reg, 'B']))
                else:
                    program.append(Instruction(op_name, [dest_reg]))

                if aliased_b_dup and dest_reg != 'B' and self.register_map.get('B') == src1:
                    program.append(Instruction("CLEAR", ['B']))
                    self.register_map['B'] = None

                self._set_register_var(dest_reg, dest_var)
                
            elif op_type == "STORE":
                src_var, dest_basin = stmt[1], stmt[2]
                reg_src = next((r for r, v in self.register_map.items() if v == src_var), None)
                if not reg_src:
                    basin = self._resolve_reload_basin(src_var)
                    if not basin:
                        raise ValueError(f"Cannot store variable {src_var}: Not loaded in any register and no input source defined")
                    
                    reg_src = self._find_free_register(idx, statements) or 'C'
                    val_in_reg = self.register_map[reg_src]
                    if val_in_reg and self._is_live(val_in_reg, idx):
                        free_reg = self._find_free_register(idx, statements)
                        if free_reg:
                            program.append(Instruction("COPY", [reg_src, free_reg]))
                            self.register_map[free_reg] = val_in_reg
                            self.register_map[reg_src] = None
                        else:
                            spill_basin = self._get_or_create_spill_basin(val_in_reg)
                            if spill_basin is not None:
                                program.append(Instruction("STORE", [reg_src, spill_basin]))
                            self.register_map[reg_src] = None
                    program.append(Instruction("LOAD", [reg_src, basin]))
                    self.register_map[reg_src] = src_var
                
                program.append(Instruction("STORE", [reg_src, dest_basin]))
                if not self._is_live(src_var, idx):
                    program.append(Instruction("CLEAR", [reg_src]))
                    self.register_map[reg_src] = None
                    
            elif op_type == "LOAD":
                dest_var, source_basin = stmt[1], stmt[2]
                candidate_regs = ['C', 'D', 'A', 'B']
                def get_reg_cost(r):
                    v = self.register_map[r]
                    if v is None:
                        return 0
                    if not self._is_live(v, idx):
                        return 1
                    if self.var_destinations.get(v) or self.var_sources.get(v):
                        return 2
                    return 3
                dest_reg = min(candidate_regs, key=get_reg_cost)
                val_in_dest = self.register_map[dest_reg]
                if val_in_dest and val_in_dest in self.live_out[idx]:
                    other_reg = next((r for r, v in self.register_map.items() if r != dest_reg and v == val_in_dest), None)
                    if other_reg is None:
                        free_reg = self._find_free_register(idx, statements)
                        if free_reg:
                            program.append(Instruction("COPY", [dest_reg, free_reg]))
                            self.register_map[free_reg] = val_in_dest
                            self.register_map[dest_reg] = None
                        else:
                            spill_basin = self._get_or_create_spill_basin(val_in_dest)
                            if spill_basin is not None:
                                program.append(Instruction("STORE", [dest_reg, spill_basin]))
                            self.register_map[dest_reg] = None
                program.append(Instruction("LOAD", [dest_reg, source_basin]))
                self._set_register_var(dest_reg, dest_var)
                
            elif op_type == "CALL_SUB":
                sub_name = stmt[1]
                program.append(Instruction("CALL", [sub_name]))
                
            elif op_type in ("RETURN", "RET"):
                program.append(Instruction("RET", []))
                
            elif op_type == "COND_ASSIGN":
                dest_var, cond_var, true_var, false_var = stmt[1], stmt[2], stmt[3], stmt[4]
                self._allocate_to_register(cond_var, 'A', idx, statements, program)
                self._allocate_to_register(true_var, 'B', idx, statements, program, pinned_regs={'A'})
                self._allocate_to_register(false_var, 'C', idx, statements, program, pinned_regs={'A', 'B'})

                dest_reg = 'D'
                val_in_dest = self.register_map[dest_reg]
                if val_in_dest and val_in_dest in self.live_out[idx]:
                    other_reg = next(
                        (r for r, v in self.register_map.items() if r != dest_reg and v == val_in_dest),
                        None,
                    )
                    if other_reg is None:
                        free_reg = self._find_free_register(
                            idx, statements, exclude_regs={'A', 'B', 'C', 'D'}
                        )
                        if free_reg:
                            program.append(Instruction("COPY", [dest_reg, free_reg]))
                            self.register_map[free_reg] = val_in_dest
                            self.register_map[dest_reg] = None
                        else:
                            spill_basin = self._get_or_create_spill_basin(val_in_dest)
                            if spill_basin is not None:
                                program.append(Instruction("STORE", [dest_reg, spill_basin]))
                            self.register_map[dest_reg] = None

                program.append(Instruction("COPY", ['C', dest_reg]))
                program.append(Instruction("CMOVE", [dest_reg, 'B', 'A']))
                # Clean up any temporary aliased duplicate mapping across A/B/C
                if self.register_map.get('B') == cond_var:
                    program.append(Instruction("CLEAR", ['B']))
                    self.register_map['B'] = None
                if self.register_map.get('C') in (cond_var, true_var):
                    program.append(Instruction("CLEAR", ['C']))
                    self.register_map['C'] = None
                self._set_register_var(dest_reg, dest_var)
                
            elif op_type == "LOAD_INDIRECT":
                dest_var, array_prefix, addr_var = stmt[1], stmt[2], stmt[3]
                if isinstance(addr_var, (list, tuple)):
                    self._allocate_to_register(addr_var[0], 'C', idx, statements, program)
                    self._allocate_to_register(addr_var[1], 'D', idx, statements, program)
                    reg_addr = ['C', 'D']
                else:
                    self._allocate_to_register(addr_var, 'D', idx, statements, program)
                    reg_addr = 'D'
                    
                forbidden_regs = reg_addr if isinstance(reg_addr, list) else [reg_addr]
                candidate_regs = [r for r in ['A', 'B', 'C', 'D'] if r not in forbidden_regs]
                def get_reg_cost(r):
                    v = self.register_map[r]
                    if v is None:
                        return 0
                    if not self._is_live(v, idx):
                        return 1
                    if self.var_destinations.get(v) or self.var_sources.get(v):
                        return 2
                    return 3
                dest_reg = min(candidate_regs, key=get_reg_cost)

                val_in_dest = self.register_map[dest_reg]
                if val_in_dest and val_in_dest in self.live_out[idx]:
                    other_reg = next((r for r, v in self.register_map.items() if r != dest_reg and v == val_in_dest), None)
                    if other_reg is None:
                        free_reg = self._find_free_register(idx, statements)
                        if free_reg:
                            program.append(Instruction("COPY", [dest_reg, free_reg]))
                            self.register_map[free_reg] = val_in_dest
                            self.register_map[dest_reg] = None
                        else:
                            spill_basin = self._get_or_create_spill_basin(val_in_dest)
                            if spill_basin is not None:
                                program.append(Instruction("STORE", [dest_reg, spill_basin]))
                            self.register_map[dest_reg] = None
                
                program.append(Instruction("LOAD_INDIRECT", [dest_reg, array_prefix, reg_addr]))
                self._set_register_var(dest_reg, dest_var)
                
            elif op_type == "STORE_INDIRECT":
                src_var, array_prefix, addr_var = stmt[1], stmt[2], stmt[3]
                reg_src = next((r for r, v in self.register_map.items() if v == src_var), None)
                if not reg_src:
                    raise ValueError(f"Cannot store variable {src_var}: Not loaded in any register")
                    
                forbidden_regs = ['C', 'D'] if isinstance(addr_var, (list, tuple)) else ['D']
                if reg_src in forbidden_regs:
                    safe_regs = [r for r in ['A', 'B', 'C'] if r not in forbidden_regs]
                    target_reg = None
                    for r in safe_regs:
                        if self.register_map[r] is None:
                            target_reg = r
                            break
                    if not target_reg:
                        for r in safe_regs:
                            if not self._is_live(self.register_map[r] or "", idx):
                                target_reg = r
                                break
                    if not target_reg:
                        target_reg = safe_regs[0]
                    self._allocate_to_register(src_var, target_reg, idx, statements, program)
                    reg_src = target_reg

                if isinstance(addr_var, (list, tuple)):
                    self._allocate_to_register(addr_var[0], 'C', idx, statements, program)
                    self._allocate_to_register(addr_var[1], 'D', idx, statements, program)
                    reg_src = next((r for r, v in self.register_map.items() if v == src_var), None)
                    reg_addr = ['C', 'D']
                else:
                    self._allocate_to_register(addr_var, 'D', idx, statements, program)
                    reg_src = next((r for r, v in self.register_map.items() if v == src_var), None)
                    reg_addr = 'D'
                    
                program.append(Instruction("STORE_INDIRECT", [reg_src, array_prefix, reg_addr]))
                if reg_src is not None and not self._is_live(src_var, idx):
                    program.append(Instruction("CLEAR", [reg_src]))
                    self.register_map[reg_src] = None

            elif op_type == "LABEL":
                self._spill_all_registers(idx, statements, program)
                program.append(Instruction("LABEL", [stmt[1]]))

            elif op_type == "JUMP":
                self._spill_all_registers(idx, statements, program)
                program.append(Instruction("JUMP", [stmt[1]]))

            elif op_type == "JUMP_IF_ACTIVE":
                cond_var, label_name = stmt[1], stmt[2]
                reg_cond = next((r for r, v in self.register_map.items() if v == cond_var), None)
                if not reg_cond:
                    reg_cond = self._allocate_to_register(cond_var, 'A', idx, statements, program)
                
                for reg in ['A', 'B', 'C', 'D']:
                    if reg != reg_cond:
                        var = self.register_map[reg]
                        if var is not None:
                            if self._is_live(var, idx):
                                spill_basin = self._get_or_create_spill_basin(var)
                                if spill_basin is not None:
                                    program.append(Instruction("STORE", [reg, spill_basin]))
                            program.append(Instruction("CLEAR", [reg]))
                            self.register_map[reg] = None
                
                program.append(Instruction("JUMP_IF_ACTIVE", [reg_cond, label_name]))
                var = self.register_map[reg_cond]
                if var is not None:
                    if self._is_live(var, idx):
                        spill_basin = self._get_or_create_spill_basin(var)
                        if spill_basin is not None:
                            program.append(Instruction("STORE", [reg_cond, spill_basin]))
                    program.append(Instruction("CLEAR", [reg_cond]))
                    self.register_map[reg_cond] = None

            elif op_type == "CLEAR_VAR":
                var_name = stmt[1]
                reg_var = next((r for r, v in self.register_map.items() if v == var_name), None)
                if not reg_var:
                    reg_var = self._find_free_register(idx, statements) or 'C'
                    val_in_reg = self.register_map[reg_var]
                    if val_in_reg and self._is_live(val_in_reg, idx):
                        free_reg = self._find_free_register(idx, statements)
                        if free_reg:
                            program.append(Instruction("COPY", [reg_var, free_reg]))
                            self.register_map[free_reg] = val_in_reg
                            self.register_map[reg_var] = None
                        else:
                            spill_basin = self._get_or_create_spill_basin(val_in_reg)
                            if spill_basin is not None:
                                program.append(Instruction("STORE", [reg_var, spill_basin]))
                            self.register_map[reg_var] = None
                program.append(Instruction("CLEAR", [reg_var]))
                if self._is_live(var_name, idx):
                    self.register_map[reg_var] = var_name

        program.append(Instruction("CLEAR", ["A"]))
        program.append(Instruction("CLEAR", ["B"]))
        program.append(Instruction("CLEAR", ["C"]))
        program.append(Instruction("CLEAR", ["D"]))
        
        if subroutines:
            program.append(Instruction("JUMP", ["L_COMPILER_EXIT"]))
            for sub_name, sub_def in subroutines.items():
                sub_compiler = LuminaLogosCompiler()
                sub_insts = sub_compiler.compile(
                    sub_def.get("inputs", {}),
                    sub_def.get("outputs", {}),
                    sub_def.get("statements", [])
                )
                program.append(Instruction("LABEL", [sub_name]))
                program.extend(sub_insts)
                if not sub_insts or sub_insts[-1].op.upper() not in ("RET", "RETURN"):
                    program.append(Instruction("RET", []))
            program.append(Instruction("LABEL", ["L_COMPILER_EXIT"]))
        
        return program

class _ClassicalSequencerMixin:
    def normalize_register_masses(self):
        """Locks register masses back to nominal levels (DRAM voltage regulator)."""
        for name in ["S_RA", "S_RB"]:
            bat = self.group.get_node(name + "_B")
            host = self.group.get_node(name)
            if bat["b_state"] == 1:
                host["rho"] = 40.0
                bat["rho"] = 20.0
            else:
                host["rho"] = 5.0
                bat["rho"] = 0.0

    def execute_classical_instruction(self, inst: Instruction):
        """Runs the step sequence for a single instruction."""
        op = inst.op.upper()
        
        # Determine target and register names safely
        if op == "LOAD":
            reg, basin_name = inst.args[0], inst.args[1]
            gate_name = f"GATE_{reg}"
            target_reg = f"S_R{reg}"
            bridge_id = self.group.semantic.basins[basin_name].bridge_id
            
            # Phase 1: Open gate and load (40 steps)
            for _ in range(40):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = 1.0 if reg == r else -1.0
                
                self.configure_alu_output_routing(reg)
                
                # Dynamic wormhole connection
                self.set_wormhole_connections(basin_name, is_load=True)
                for b_name, b_cfg in self.group.semantic.basins.items():
                    e_in = self.group.find_edge(b_cfg.bridge_id, "P_Sum")
                    if e_in is not None:
                        e_in["w0"] = 15.0 if b_name == basin_name else 0.0001
                    e_out = self.group.find_edge("P_Sum", b_cfg.bridge_id)
                    if e_out is not None:
                        e_out["w0"] = 0.0001
                
                # Drive bridge belief to transfer value
                hub_val = self.group.get_node(self.group.semantic.basins[basin_name].hub_id)["psi"]
                bridge_bias = 1.0 if hub_val >= 0 else -1.0
                self.group.get_node(bridge_id)["psi_bias"] = bridge_bias
                
                # Maintain non-target registers holding states
                self.apply_holding_biases_processing()
                self.group.get_node(target_reg)["psi_bias"] = bridge_bias
                
                self.apply_holding_biases_semantic()
                self.group.step(self.dt)
                self.record_telemetry()
                
            # Phase 2: Close gate (15 steps)
            for _ in range(15):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = -1.0
                self.configure_alu_output_routing(None)
                self.set_wormhole_connections(None, is_load=True)
                for b_name, b_cfg in self.group.semantic.basins.items():
                    e_in = self.group.find_edge(b_cfg.bridge_id, "P_Sum")
                    if e_in is not None:
                        e_in["w0"] = 0.0001
                    e_out = self.group.find_edge("P_Sum", b_cfg.bridge_id)
                    if e_out is not None:
                        e_out["w0"] = 0.0001
                self.apply_holding_biases_processing()
                self.apply_holding_biases_semantic()
                self.group.step(self.dt)
                self.record_telemetry()

        elif op == "LOAD_INDIRECT":
            reg, array_prefix, addr_reg = inst.args[0], inst.args[1], inst.args[2]
            # Decode 1-bit or 2-bit address registers
            if isinstance(addr_reg, list):
                msb_state = self.group.get_node(f"S_R{addr_reg[0]}_B")["b_state"]
                lsb_state = self.group.get_node(f"S_R{addr_reg[1]}_B")["b_state"]
                msb = 1 if msb_state == 1 else 0
                lsb = 1 if lsb_state == 1 else 0
                index = (msb << 1) | lsb
            else:
                addr_state = self.group.get_node(f"S_R{addr_reg}_B")["b_state"]
                index = 1 if addr_state == 1 else 0
                
            # Apply Bank Paging: if Basin_Page exists and is active, offset by 4
            if "Basin_Page" in self.group.semantic.basins:
                page_hub = self.group.semantic.basins["Basin_Page"].hub_id
                page_active = self.group.get_node(page_hub)["psi"] >= 0
                if page_active:
                    index += 4
            basin_name = f"Basin_{array_prefix}{index}"
            
            gate_name = f"GATE_{reg}"
            target_reg = f"S_R{reg}"
            bridge_id = self.group.semantic.basins[basin_name].bridge_id
            
            # Phase 1: Open gate and load (40 steps)
            for _ in range(40):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = 1.0 if reg == r else -1.0
                
                self.configure_alu_output_routing(reg)
                
                # Dynamic wormhole connection
                self.set_wormhole_connections(basin_name, is_load=True)
                for b_name, b_cfg in self.group.semantic.basins.items():
                    e_in = self.group.find_edge(b_cfg.bridge_id, "P_Sum")
                    if e_in is not None:
                        e_in["w0"] = 15.0 if b_name == basin_name else 0.0001
                    e_out = self.group.find_edge("P_Sum", b_cfg.bridge_id)
                    if e_out is not None:
                        e_out["w0"] = 0.0001
                
                # Drive bridge belief to transfer value
                hub_val = self.group.get_node(self.group.semantic.basins[basin_name].hub_id)["psi"]
                bridge_bias = 1.0 if hub_val >= 0 else -1.0
                self.group.get_node(bridge_id)["psi_bias"] = bridge_bias
                
                # Maintain non-target registers holding states
                self.apply_holding_biases_processing()
                self.group.get_node(target_reg)["psi_bias"] = bridge_bias
                
                self.apply_holding_biases_semantic()
                self.group.step(self.dt)
                self.record_telemetry()
                
            # Phase 2: Close gate (15 steps)
            for _ in range(15):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = -1.0
                self.configure_alu_output_routing(None)
                self.set_wormhole_connections(None, is_load=True)
                for b_name, b_cfg in self.group.semantic.basins.items():
                    e_in = self.group.find_edge(b_cfg.bridge_id, "P_Sum")
                    if e_in is not None:
                        e_in["w0"] = 0.0001
                    e_out = self.group.find_edge("P_Sum", b_cfg.bridge_id)
                    if e_out is not None:
                        e_out["w0"] = 0.0001
                self.apply_holding_biases_processing()
                self.apply_holding_biases_semantic()
                self.group.step(self.dt)
                self.record_telemetry()

        elif op == "STORE":
            reg, basin_name = inst.args[0], inst.args[1]  # Expected 'C', 'Basin_C'
            bridge_id = self.group.semantic.basins[basin_name].bridge_id
            
            # Phase 1: Open write gate and store (30 steps)
            for _ in range(30):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = 1.0 if reg == r else -1.0
                
                self.configure_alu_output_routing(reg)
                self.set_wormhole_connections(basin_name, is_load=False)
                for b_name, b_cfg in self.group.semantic.basins.items():
                    e_in = self.group.find_edge(b_cfg.bridge_id, "P_Sum")
                    if e_in is not None:
                        e_in["w0"] = 0.0001
                    e_out = self.group.find_edge("P_Sum", b_cfg.bridge_id)
                    if e_out is not None:
                        e_out["w0"] = 15.0 if b_name == basin_name else 0.0001
                
                self.apply_holding_biases_processing()
                self.apply_holding_biases_semantic()
                
                reg_state = self.group.get_node(f"S_R{reg}_B")["b_state"]
                state_val = 1.0 if reg_state == 1 else -1.0
                self.group.get_node(f"S_R{reg}")["psi_bias"] = state_val
                for nid in self.group.semantic.basins[basin_name].node_ids:
                    self.group.get_node(nid)["psi_bias"] = state_val
                
                self.group.step(dt=self.dt)
                self.record_telemetry()
                
            # Phase 2: Close gate and hold (20 steps)
            for _ in range(20):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = -1.0
                self.configure_alu_output_routing(None)
                self.set_wormhole_connections(None, is_load=False)
                for b_name, b_cfg in self.group.semantic.basins.items():
                    e_in = self.group.find_edge(b_cfg.bridge_id, "P_Sum")
                    if e_in is not None:
                        e_in["w0"] = 0.0001
                    e_out = self.group.find_edge("P_Sum", b_cfg.bridge_id)
                    if e_out is not None:
                        e_out["w0"] = 0.0001
                self.apply_holding_biases_processing()
                self.apply_holding_biases_semantic()
                self.group.step(dt=self.dt)
                self.record_telemetry()

        elif op == "STORE_INDIRECT":
            reg, array_prefix, addr_reg = inst.args[0], inst.args[1], inst.args[2]
            # Decode 1-bit or 2-bit address registers
            if isinstance(addr_reg, list):
                msb_state = self.group.get_node(f"S_R{addr_reg[0]}_B")["b_state"]
                lsb_state = self.group.get_node(f"S_R{addr_reg[1]}_B")["b_state"]
                msb = 1 if msb_state == 1 else 0
                lsb = 1 if lsb_state == 1 else 0
                index = (msb << 1) | lsb
            else:
                addr_state = self.group.get_node(f"S_R{addr_reg}_B")["b_state"]
                index = 1 if addr_state == 1 else 0
                
            # Apply Bank Paging: if Basin_Page exists and is active, offset by 4
            if "Basin_Page" in self.group.semantic.basins:
                page_hub = self.group.semantic.basins["Basin_Page"].hub_id
                page_active = self.group.get_node(page_hub)["psi"] >= 0
                if page_active:
                    index += 4
            basin_name = f"Basin_{array_prefix}{index}"
            
            bridge_id = self.group.semantic.basins[basin_name].bridge_id
            
            # Phase 1: Open write gate and store (30 steps)
            for _ in range(30):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = 1.0 if reg == r else -1.0
                
                self.configure_alu_output_routing(reg)
                self.set_wormhole_connections(basin_name, is_load=False)
                for b_name, b_cfg in self.group.semantic.basins.items():
                    e_in = self.group.find_edge(b_cfg.bridge_id, "P_Sum")
                    if e_in is not None:
                        e_in["w0"] = 0.0001
                    e_out = self.group.find_edge("P_Sum", b_cfg.bridge_id)
                    if e_out is not None:
                        e_out["w0"] = 15.0 if b_name == basin_name else 0.0001
                
                self.apply_holding_biases_processing()
                self.apply_holding_biases_semantic()
                
                reg_state = self.group.get_node(f"S_R{reg}_B")["b_state"]
                state_val = 1.0 if reg_state == 1 else -1.0
                self.group.get_node(f"S_R{reg}")["psi_bias"] = state_val
                for nid in self.group.semantic.basins[basin_name].node_ids:
                    self.group.get_node(nid)["psi_bias"] = state_val
                
                self.group.step(self.dt)
                self.record_telemetry()
                
            # Phase 2: Close gate and hold (20 steps)
            for _ in range(20):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = -1.0
                self.configure_alu_output_routing(None)
                self.set_wormhole_connections(None, is_load=False)
                for b_name, b_cfg in self.group.semantic.basins.items():
                    e_in = self.group.find_edge(b_cfg.bridge_id, "P_Sum")
                    if e_in is not None:
                        e_in["w0"] = 0.0001
                    e_out = self.group.find_edge("P_Sum", b_cfg.bridge_id)
                    if e_out is not None:
                        e_out["w0"] = 0.0001
                self.apply_holding_biases_processing()
                self.apply_holding_biases_semantic()
                self.group.step(dt=self.dt)
                self.record_telemetry()

        elif op in ("OR", "AND", "OR_MS", "AND_MS", "NOT", "NAND", "NOR", "XOR", "XNOR"):
            # Determine destination register (defaults to 'C')
            dest = inst.args[0] if len(inst.args) > 0 else 'C'
            dest_reg = f"S_R{dest}"
            dest_gate = f"GATE_{dest}"
            
            # Determine if we are doing physical threshold logic or mixed-signal logic
            is_mixed_signal = op in ("OR_MS", "AND_MS", "NOT", "NAND", "NOR", "XOR", "XNOR")
            
            if is_mixed_signal:
                # Read register states from memristive batteries A and B
                latched_A = self.group.get_node("S_RA_B")["b_state"] == 1
                latched_B = self.group.get_node("S_RB_B")["b_state"] == 1
                
                if op == "AND_MS":
                    should_trigger = latched_A and latched_B
                elif op == "OR_MS":
                    should_trigger = latched_A or latched_B
                elif op == "NOT":
                    src = inst.args[1] if len(inst.args) > 1 else 'A'
                    val = latched_A if src == 'A' else latched_B
                    should_trigger = not val
                elif op == "NAND":
                    should_trigger = not (latched_A and latched_B)
                elif op == "NOR":
                    should_trigger = not (latched_A or latched_B)
                elif op == "XOR":
                    should_trigger = latched_A != latched_B
                elif op == "XNOR":
                    should_trigger = latched_A == latched_B
                
                # Mixed-signal compute: drive accumulator dest directly based on should_trigger
                duration = 30
                for _ in range(duration):
                    for r in ['A', 'B', 'C', 'D']:
                        g_id = f"GATE_{r}"
                        if g_id in self.group.engine.physics.node_by_id:
                            self.group.get_node(g_id)["psi_bias"] = 1.0 if r == dest else -1.0
                    self.configure_alu_output_routing(dest)
                    self.set_wormhole_connections(None, is_load=True)
                    for b_name, b_cfg in self.group.semantic.basins.items():
                        try:
                            self.group.get_edge(b_cfg.bridge_id, "P_Sum")["w0"] = 0.0001
                        except StopIteration:
                            pass
                        try:
                            self.group.get_edge("P_Sum", b_cfg.bridge_id)["w0"] = 0.0001
                        except StopIteration:
                            pass
                    
                    self.apply_holding_biases_processing()
                    self.apply_holding_biases_semantic()
                    
                    state_dest = 1.0 if should_trigger else -1.0
                    self.group.get_node(dest_reg)["psi_bias"] = state_dest
                    self.group.get_node(dest_reg)["psi"] = state_dest
                    
                    self.group.step(dt=self.dt)
                    self.record_telemetry()
            else:
                # Purely physical threshold logic for OR / AND
                bias_val = 0.18 if op == "OR" else 0.19
                duration = 30 if op == "OR" else 29
                
                # Phase 1: Open ALU Gates and Compute
                for _ in range(duration):
                    for r in ['A', 'B', 'C', 'D']:
                        g_id = f"GATE_{r}"
                        if g_id in self.group.engine.physics.node_by_id:
                            self.group.get_node(g_id)["psi_bias"] = 1.0 if r in ('A', 'B', dest) else -1.0
                    self.configure_alu_output_routing(dest)
                    self.set_wormhole_connections(None, is_load=True)
                    for b_name, b_cfg in self.group.semantic.basins.items():
                        try:
                            self.group.get_edge(b_cfg.bridge_id, "P_Sum")["w0"] = 0.0001
                        except StopIteration:
                            pass
                        try:
                            self.group.get_edge("P_Sum", b_cfg.bridge_id)["w0"] = 0.0001
                        except StopIteration:
                            pass
                    
                    self.apply_holding_biases_processing()
                    self.apply_holding_biases_semantic()
                    self.group.get_node(dest_reg)["psi_bias"] = bias_val
                    
                    self.group.step(dt=self.dt)
                    self.record_telemetry()
            
            # Common Phase 2: Close Gates and Settle (25 steps)
            for _ in range(25):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = -1.0
                self.configure_alu_output_routing(dest)
                self.set_wormhole_connections(None, is_load=True)
                self.apply_holding_biases_processing()
                if not is_mixed_signal:
                    self.group.get_node(dest_reg)["psi_bias"] = bias_val
                self.apply_holding_biases_semantic()
                self.group.step(dt=self.dt)
                self.record_telemetry()

        elif op == "COPY":
            src, dest = inst.args[0], inst.args[1]  # Expect 'C', 'A'
            src_reg = f"S_R{src}"
            src_reg_b = f"S_R{src}_B"
            dest_reg = f"S_R{dest}"
            
            # Phase 1: Route through Summing Junction (30 steps)
            for _ in range(30):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = 1.0 if (r == src or r == dest) else -1.0
                self.configure_alu_output_routing(dest if dest in ('C', 'D') else (src if src in ('C', 'D') else None))
                self.set_wormhole_connections(None, is_load=True)
                
                c_state = self.group.get_node(src_reg_b)["b_state"]
                self.group.get_node(src_reg)["psi_bias"] = 1.0 if c_state == 1 else -1.0
                # Destination bias dynamic assist
                self.group.get_node(dest_reg)["psi_bias"] = 0.5 if c_state == 1 else -1.0
                
                # Keep other registers holding
                for r in ['A', 'B', 'C', 'D']:
                    if r != src and r != dest:
                        other_reg = f"S_R{r}"
                        if other_reg + "_B" in self.group.engine.physics.node_by_id:
                            other_state = self.group.get_node(other_reg + "_B")["b_state"]
                            self.group.get_node(other_reg)["psi_bias"] = 1.0 if other_state == 1 else -1.0
                
                self.apply_holding_biases_semantic()
                self.group.step(dt=self.dt)
                self.record_telemetry()
                
            # Phase 2: Close Gates and Hold (15 steps)
            for _ in range(15):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = -1.0
                self.configure_alu_output_routing(None)
                self.set_wormhole_connections(None, is_load=True)
                self.apply_holding_biases_processing()
                self.apply_holding_biases_semantic()
                self.group.step(dt=self.dt)
                self.record_telemetry()

        elif op == "CMOVE":
            dest, src, cond = inst.args[0], inst.args[1], inst.args[2]
            src_reg = f"S_R{src}"
            src_reg_b = f"S_R{src}_B"
            dest_reg = f"S_R{dest}"
            cond_reg_b = f"S_R{cond}_B"
            
            # Read condition battery state
            cond_active = (self.group.get_node(cond_reg_b)["b_state"] == 1)
            
            # Phase 1: Route through Summing Junction (30 steps)
            for _ in range(30):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        if cond_active and (r == src or r == dest):
                            self.group.get_node(g_id)["psi_bias"] = 1.0
                        else:
                            self.group.get_node(g_id)["psi_bias"] = -1.0
                            
                self.configure_alu_output_routing(dest if dest in ('C', 'D') else (src if src in ('C', 'D') else None))
                self.set_wormhole_connections(None, is_load=True)
                
                src_state = self.group.get_node(src_reg_b)["b_state"]
                if cond_active:
                    self.group.get_node(src_reg)["psi_bias"] = 1.0 if src_state == 1 else -1.0
                    self.group.get_node(dest_reg)["psi_bias"] = 0.5 if src_state == 1 else -1.0
                else:
                    self.group.get_node(src_reg)["psi_bias"] = 1.0 if src_state == 1 else -1.0
                    dest_state = self.group.get_node(dest_reg + "_B")["b_state"]
                    self.group.get_node(dest_reg)["psi_bias"] = 1.0 if dest_state == 1 else -1.0
                
                # Keep other registers holding
                for r in ['A', 'B', 'C', 'D']:
                    if r != src and r != dest:
                        other_reg = f"S_R{r}"
                        if other_reg + "_B" in self.group.engine.physics.node_by_id:
                            other_state = self.group.get_node(other_reg + "_B")["b_state"]
                            self.group.get_node(other_reg)["psi_bias"] = 1.0 if other_state == 1 else -1.0
                
                self.apply_holding_biases_semantic()
                self.group.step(dt=self.dt)
                self.record_telemetry()
                
            # Phase 2: Close Gates and Hold (15 steps)
            for _ in range(15):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = -1.0
                self.configure_alu_output_routing(None)
                self.set_wormhole_connections(None, is_load=True)
                self.apply_holding_biases_processing()
                self.apply_holding_biases_semantic()
                self.group.step(dt=self.dt)
                self.record_telemetry()

        elif op == "CLEAR":
            reg = inst.args[0]  # Expect 'C'
            reg_host = f"S_R{reg}"
            reg_bat = f"S_R{reg}_B"
            
            # Phase 1: Collapse Battery (30 steps)
            for _ in range(30):
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = -1.0
                self.configure_alu_output_routing(None)
                self.set_wormhole_connections(None, is_load=True)
                
                # Maintain other registers
                self.apply_holding_biases_processing()
                
                # Actively discharge charge and force bias negative
                self.group.get_node(reg_bat)["b_charge"] = 0.0
                self.group.get_node(reg_bat)["psi_bias"] = -1.0
                self.group.get_node(reg_bat)["psi"] = -1.0
                self.group.get_node(reg_bat)["b_state"] = -1
                self.group.get_node(reg_host)["psi_bias"] = -1.0
                self.group.get_node(reg_host)["psi"] = -1.0
                self.apply_holding_biases_semantic()
                self.group.step(dt=self.dt)
                self.record_telemetry()

        elif op == "RESET_CORE":
            # Ground summing junction and clear fluxes (20 steps)
            for _ in range(20):
                # Programmatic ground on tick 1
                self.set_wormhole_connections(None, is_load=True)
                self.configure_alu_output_routing(None, default_w0=5.0)
                for node_id in ["GATE_A", "GATE_B", "GATE_C", "GATE_D", "P_Sum", "S_RC", "S_RC_B", "S_RD", "S_RD_B"]:
                    if node_id not in self.group.engine.physics.node_by_id:
                        continue
                    node = self.group.get_node(node_id)
                    node["psi"] = -1.0 if node_id != "P_Sum" else 0.0
                    if node_id in ("S_RC", "S_RD"):
                        node["rho"] = 5.0
                    elif node_id in ("S_RC_B", "S_RD_B"):
                        node["rho"] = 0.0
                        node["b_state"] = -1
                        node["b_charge"] = 0.0
                        node["psi_bias"] = -1.0
                    else:
                        node["rho"] = 0.0
                for edge in self.group.engine.physics.edges:
                    edge["flux"] = 0.0
                
                # DRAM mass regulation normalization
                self.normalize_register_masses()
                
                for r in ['A', 'B', 'C', 'D']:
                    g_id = f"GATE_{r}"
                    if g_id in self.group.engine.physics.node_by_id:
                        self.group.get_node(g_id)["psi_bias"] = -1.0
                self.apply_holding_biases_processing()
                self.apply_holding_biases_semantic()
                self.group.step(dt=self.dt)
                self.record_telemetry()
