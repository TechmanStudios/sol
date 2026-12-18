from lumina_compiler import LuminaAgent


class PointerCoprocessorSoC2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {
            'run_en': 'Basin_RunEN',
            'rx_d0': 'Basin_RX0',
            'rx_d1': 'Basin_RX1',
            'i0_m0': 'Basin_I0_M0',
            'i0_m1': 'Basin_I0_M1',
            'i0_op': 'Basin_I0_OP',
            'i0_b0': 'Basin_I0_B0',
            'i0_b1': 'Basin_I0_B1',
            'i0_jnz': 'Basin_I0_JNZ',
            'i1_m0': 'Basin_I1_M0',
            'i1_m1': 'Basin_I1_M1',
            'i1_op': 'Basin_I1_OP',
            'i1_b0': 'Basin_I1_B0',
            'i1_b1': 'Basin_I1_B1',
            'i1_jnz': 'Basin_I1_JNZ',
            'i2_m0': 'Basin_I2_M0',
            'i2_m1': 'Basin_I2_M1',
            'i2_op': 'Basin_I2_OP',
            'i2_b0': 'Basin_I2_B0',
            'i2_b1': 'Basin_I2_B1',
            'i2_jnz': 'Basin_I2_JNZ',
            'i3_m0': 'Basin_I3_M0',
            'i3_m1': 'Basin_I3_M1',
            'i3_op': 'Basin_I3_OP',
            'i3_b0': 'Basin_I3_B0',
            'i3_b1': 'Basin_I3_B1',
            'i3_jnz': 'Basin_I3_JNZ',
        }
        self.outputs = {
            'pc0': 'Basin_PC0',
            'pc1': 'Basin_PC1',
            'acc0': 'Basin_ACC0',
            'acc1': 'Basin_ACC1',
            'ptr0': 'Basin_PTR0',
            'ptr1': 'Basin_PTR1',
            'm0_0': 'Basin_M0_0',
            'm0_1': 'Basin_M0_1',
            'm1_0': 'Basin_M1_0',
            'm1_1': 'Basin_M1_1',
            'm2_0': 'Basin_M2_0',
            'm2_1': 'Basin_M2_1',
            'm3_0': 'Basin_M3_0',
            'm3_1': 'Basin_M3_1',
            'tx_valid': 'Basin_TXV',
            'tx_d0': 'Basin_TX0',
            'tx_d1': 'Basin_TX1',
        }

        self.mux_m0_01 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i0_m0', 'b': 'i1_m0'}, outputs={'out': 'rom_m0_01'})
        self.mux_m0_23 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i2_m0', 'b': 'i3_m0'}, outputs={'out': 'rom_m0_23'})
        self.mux_m0_top = self.use_component('multiplexer', inputs={'sel': 'pc1', 'a': 'rom_m0_01', 'b': 'rom_m0_23'}, outputs={'out': 'dec_m0'})

        self.mux_m1_01 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i0_m1', 'b': 'i1_m1'}, outputs={'out': 'rom_m1_01'})
        self.mux_m1_23 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i2_m1', 'b': 'i3_m1'}, outputs={'out': 'rom_m1_23'})
        self.mux_m1_top = self.use_component('multiplexer', inputs={'sel': 'pc1', 'a': 'rom_m1_01', 'b': 'rom_m1_23'}, outputs={'out': 'dec_m1'})

        self.mux_op_01 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i0_op', 'b': 'i1_op'}, outputs={'out': 'rom_op_01'})
        self.mux_op_23 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i2_op', 'b': 'i3_op'}, outputs={'out': 'rom_op_23'})
        self.mux_op_top = self.use_component('multiplexer', inputs={'sel': 'pc1', 'a': 'rom_op_01', 'b': 'rom_op_23'}, outputs={'out': 'dec_op'})

        self.mux_b0_01 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i0_b0', 'b': 'i1_b0'}, outputs={'out': 'rom_b0_01'})
        self.mux_b0_23 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i2_b0', 'b': 'i3_b0'}, outputs={'out': 'rom_b0_23'})
        self.mux_b0_top = self.use_component('multiplexer', inputs={'sel': 'pc1', 'a': 'rom_b0_01', 'b': 'rom_b0_23'}, outputs={'out': 'dec_b0'})

        self.mux_b1_01 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i0_b1', 'b': 'i1_b1'}, outputs={'out': 'rom_b1_01'})
        self.mux_b1_23 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i2_b1', 'b': 'i3_b1'}, outputs={'out': 'rom_b1_23'})
        self.mux_b1_top = self.use_component('multiplexer', inputs={'sel': 'pc1', 'a': 'rom_b1_01', 'b': 'rom_b1_23'}, outputs={'out': 'dec_b1'})

        self.mux_jnz_01 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i0_jnz', 'b': 'i1_jnz'}, outputs={'out': 'rom_jnz_01'})
        self.mux_jnz_23 = self.use_component('multiplexer', inputs={'sel': 'pc0', 'a': 'i2_jnz', 'b': 'i3_jnz'}, outputs={'out': 'rom_jnz_23'})
        self.mux_jnz_top = self.use_component('multiplexer', inputs={'sel': 'pc1', 'a': 'rom_jnz_01', 'b': 'rom_jnz_23'}, outputs={'out': 'dec_jnz'})

        self.alu = self.use_component(
            'micro_alu_2bit',
            inputs={'op': 'dec_op', 'a0': 'acc0', 'b0': 'dec_b0', 'a1': 'acc1', 'b1': 'dec_b1'},
            outputs={'y0': 'alu_y0', 'y1': 'alu_y1', 'cout': 'alu_cout'},
        )
        self.ram = self.use_component(
            'regfile_4x2bit',
            inputs={'we': 'ram_we', 'waddr0': 'ptr0', 'waddr1': 'ptr1', 'wdata0': 'acc0', 'wdata1': 'acc1', 'raddr0': 'ptr0', 'raddr1': 'ptr1'},
            outputs={'rdata0': 'ram_rd0', 'rdata1': 'ram_rd1', 'm0_0': 'm0_0', 'm0_1': 'm0_1', 'm1_0': 'm1_0', 'm1_1': 'm1_1', 'm2_0': 'm2_0', 'm2_1': 'm2_1', 'm3_0': 'm3_0', 'm3_1': 'm3_1'},
        )

        self.ptr_mux0 = self.use_component('multiplexer', inputs={'sel': 'dec_op', 'a': 'dec_b0', 'b': 'acc0'}, outputs={'out': 'ptr_in0'})
        self.ptr_mux1 = self.use_component('multiplexer', inputs={'sel': 'dec_op', 'a': 'dec_b1', 'b': 'acc1'}, outputs={'out': 'ptr_in1'})

        self.wb_lo0 = self.use_component('multiplexer', inputs={'sel': 'dec_m1', 'a': 'alu_y0', 'b': 'ram_rd0'}, outputs={'out': 'wb_a0'})
        self.wb_lo1 = self.use_component('multiplexer', inputs={'sel': 'dec_m1', 'a': 'alu_y1', 'b': 'ram_rd1'}, outputs={'out': 'wb_a1'})
        self.wb_top0 = self.use_component('multiplexer', inputs={'sel': 'dec_m0', 'a': 'wb_a0', 'b': 'rx_d0'}, outputs={'out': 'wb0'})
        self.wb_top1 = self.use_component('multiplexer', inputs={'sel': 'dec_m0', 'a': 'wb_a1', 'b': 'rx_d1'}, outputs={'out': 'wb1'})

        self.ptr = self.use_component('accumulator_2bit', inputs={'d0': 'ptr_in0', 'd1': 'ptr_in1', 'en': 'ptr_we'}, outputs={'q0': 'ptr0', 'q1': 'ptr1'})
        self.acc = self.use_component('accumulator_2bit', inputs={'d0': 'wb0', 'd1': 'wb1', 'en': 'acc_we'}, outputs={'q0': 'acc0', 'q1': 'acc1'})
        self.pc = self.use_component('program_counter_2bit', inputs={'en': 'run_en', 'load_branch': 'take_br', 'target0': 'dec_b0', 'target1': 'dec_b1'}, outputs={'pc0': 'pc0', 'pc1': 'pc1'})

    def flow(self):
        self.mux_m0_01.run()
        self.mux_m0_23.run()
        self.mux_m0_top.run()
        self.mux_m1_01.run()
        self.mux_m1_23.run()
        self.mux_m1_top.run()
        self.mux_op_01.run()
        self.mux_op_23.run()
        self.mux_op_top.run()
        self.mux_b0_01.run()
        self.mux_b0_23.run()
        self.mux_b0_top.run()
        self.mux_b1_01.run()
        self.mux_b1_23.run()
        self.mux_b1_top.run()
        self.mux_jnz_01.run()
        self.mux_jnz_23.run()
        self.mux_jnz_top.run()

        self.active = self.run_en & (~self.dec_jnz)
        self.is_alu = (~self.dec_m1) & (~self.dec_m0)
        self.is_ptr = (~self.dec_m1) & self.dec_m0
        self.is_mem = self.dec_m1 & (~self.dec_m0)
        self.is_chan = self.dec_m1 & self.dec_m0
        self.take_br = self.dec_jnz & (self.acc0 | self.acc1)
        self.ram_we = self.active & self.is_mem & self.dec_op
        self.ptr_we = self.active & self.is_ptr
        self.acc_we = self.active & (self.is_alu | (self.is_mem & (~self.dec_op)) | (self.is_chan & (~self.dec_op)))
        self.tx_valid = self.active & self.is_chan & self.dec_op
        self.tx_d0 = self.acc0 & self.tx_valid
        self.tx_d1 = self.acc1 & self.tx_valid

        self.alu.run()
        self.ram.run()
        self.ptr_mux0.run()
        self.ptr_mux1.run()
        self.wb_lo0.run()
        self.wb_lo1.run()
        self.wb_top0.run()
        self.wb_top1.run()

        self.ptr.run()
        self.acc.run()
        self.pc.run()
