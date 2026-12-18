from lumina_compiler import LuminaAgent


class MicroCPU2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {
            'run_en': 'Basin_RunEN',
            'i0_op': 'Basin_I0_OP', 'i0_b0': 'Basin_I0_B0', 'i0_b1': 'Basin_I0_B1', 'i0_jnz': 'Basin_I0_JNZ',
            'i1_op': 'Basin_I1_OP', 'i1_b0': 'Basin_I1_B0', 'i1_b1': 'Basin_I1_B1', 'i1_jnz': 'Basin_I1_JNZ',
            'i2_op': 'Basin_I2_OP', 'i2_b0': 'Basin_I2_B0', 'i2_b1': 'Basin_I2_B1', 'i2_jnz': 'Basin_I2_JNZ',
            'i3_op': 'Basin_I3_OP', 'i3_b0': 'Basin_I3_B0', 'i3_b1': 'Basin_I3_B1', 'i3_jnz': 'Basin_I3_JNZ',
        }
        self.outputs = {
            'pc0': 'Basin_PC0',
            'pc1': 'Basin_PC1',
            'acc0': 'Basin_ACC0',
            'acc1': 'Basin_ACC1',
        }

        self.mux_op_01 = self.use_component(
            'multiplexer',
            inputs={'a': 'i0_op', 'b': 'i1_op', 'sel': 'pc0'},
            outputs={'out': 'op_01'},
        )
        self.mux_op_23 = self.use_component(
            'multiplexer',
            inputs={'a': 'i2_op', 'b': 'i3_op', 'sel': 'pc0'},
            outputs={'out': 'op_23'},
        )
        self.mux_op = self.use_component(
            'multiplexer',
            inputs={'a': 'op_01', 'b': 'op_23', 'sel': 'pc1'},
            outputs={'out': 'dec_op'},
        )

        self.mux_b0_01 = self.use_component(
            'multiplexer',
            inputs={'a': 'i0_b0', 'b': 'i1_b0', 'sel': 'pc0'},
            outputs={'out': 'b0_01'},
        )
        self.mux_b0_23 = self.use_component(
            'multiplexer',
            inputs={'a': 'i2_b0', 'b': 'i3_b0', 'sel': 'pc0'},
            outputs={'out': 'b0_23'},
        )
        self.mux_b0 = self.use_component(
            'multiplexer',
            inputs={'a': 'b0_01', 'b': 'b0_23', 'sel': 'pc1'},
            outputs={'out': 'dec_b0'},
        )

        self.mux_b1_01 = self.use_component(
            'multiplexer',
            inputs={'a': 'i0_b1', 'b': 'i1_b1', 'sel': 'pc0'},
            outputs={'out': 'b1_01'},
        )
        self.mux_b1_23 = self.use_component(
            'multiplexer',
            inputs={'a': 'i2_b1', 'b': 'i3_b1', 'sel': 'pc0'},
            outputs={'out': 'b1_23'},
        )
        self.mux_b1 = self.use_component(
            'multiplexer',
            inputs={'a': 'b1_01', 'b': 'b1_23', 'sel': 'pc1'},
            outputs={'out': 'dec_b1'},
        )

        self.mux_jnz_01 = self.use_component(
            'multiplexer',
            inputs={'a': 'i0_jnz', 'b': 'i1_jnz', 'sel': 'pc0'},
            outputs={'out': 'jnz_01'},
        )
        self.mux_jnz_23 = self.use_component(
            'multiplexer',
            inputs={'a': 'i2_jnz', 'b': 'i3_jnz', 'sel': 'pc0'},
            outputs={'out': 'jnz_23'},
        )
        self.mux_jnz = self.use_component(
            'multiplexer',
            inputs={'a': 'jnz_01', 'b': 'jnz_23', 'sel': 'pc1'},
            outputs={'out': 'dec_jnz'},
        )

        self.alu = self.use_component(
            'micro_alu_2bit',
            inputs={'op': 'dec_op', 'a0': 'acc0', 'b0': 'dec_b0', 'a1': 'acc1', 'b1': 'dec_b1'},
            outputs={'y0': 'alu_y0', 'y1': 'alu_y1', 'cout': 'alu_cout'},
        )
        self.acc = self.use_component(
            'accumulator_2bit',
            inputs={'d0': 'alu_y0', 'd1': 'alu_y1', 'en': 'acc_we'},
            outputs={'q0': 'acc0', 'q1': 'acc1'},
        )
        self.pc = self.use_component(
            'program_counter_2bit',
            inputs={'en': 'run_en', 'load_branch': 'take_br', 'target0': 'dec_b0', 'target1': 'dec_b1'},
            outputs={'pc0': 'pc0', 'pc1': 'pc1'},
        )

    def flow(self):
        self.mux_op_01.run()
        self.mux_op_23.run()
        self.mux_op.run()

        self.mux_b0_01.run()
        self.mux_b0_23.run()
        self.mux_b0.run()

        self.mux_b1_01.run()
        self.mux_b1_23.run()
        self.mux_b1.run()

        self.mux_jnz_01.run()
        self.mux_jnz_23.run()
        self.mux_jnz.run()

        self.take_br = self.dec_jnz & (self.acc0 | self.acc1)
        self.acc_we = self.run_en & (~self.dec_jnz)

        self.alu.run()

        self.acc.run()
        self.pc.run()
