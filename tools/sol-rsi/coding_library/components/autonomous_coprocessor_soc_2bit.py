from lumina_compiler import LuminaAgent


class AutonomousCoprocessorSoC2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {
            'run_en': 'Basin_RunEN',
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
            'rx_q0': 'Basin_RXQ0',
            'rx_q1': 'Basin_RXQ1',
            'tx_valid': 'Basin_TXV',
            'tx_d0': 'Basin_TX0',
            'tx_d1': 'Basin_TX1',
        }
        self.host = self.use_component(
            'pointer_coprocessor_soc_2bit',
            inputs={
                'run_en': 'run_en',
                'rx_d0': 'rx_q0',
                'rx_d1': 'rx_q1',
                'i0_m0': 'i0_m0',
                'i0_m1': 'i0_m1',
                'i0_op': 'i0_op',
                'i0_b0': 'i0_b0',
                'i0_b1': 'i0_b1',
                'i0_jnz': 'i0_jnz',
                'i1_m0': 'i1_m0',
                'i1_m1': 'i1_m1',
                'i1_op': 'i1_op',
                'i1_b0': 'i1_b0',
                'i1_b1': 'i1_b1',
                'i1_jnz': 'i1_jnz',
                'i2_m0': 'i2_m0',
                'i2_m1': 'i2_m1',
                'i2_op': 'i2_op',
                'i2_b0': 'i2_b0',
                'i2_b1': 'i2_b1',
                'i2_jnz': 'i2_jnz',
                'i3_m0': 'i3_m0',
                'i3_m1': 'i3_m1',
                'i3_op': 'i3_op',
                'i3_b0': 'i3_b0',
                'i3_b1': 'i3_b1',
                'i3_jnz': 'i3_jnz',
            },
            outputs={
                'pc0': 'pc0',
                'pc1': 'pc1',
                'acc0': 'acc0',
                'acc1': 'acc1',
                'ptr0': 'ptr0',
                'ptr1': 'ptr1',
                'm0_0': 'm0_0',
                'm0_1': 'm0_1',
                'm1_0': 'm1_0',
                'm1_1': 'm1_1',
                'm2_0': 'm2_0',
                'm2_1': 'm2_1',
                'm3_0': 'm3_0',
                'm3_1': 'm3_1',
                'tx_valid': 'tx_valid',
                'tx_d0': 'tx_d0',
                'tx_d1': 'tx_d1',
            },
        )
        self.inc = self.use_component(
            'half_adder',
            inputs={'x': 'tx_d0', 'y': 'one'},
            outputs={'sum': 'fn0', 'cout': 'inc_c0'},
        )
        self.rx_reg = self.use_component(
            'accumulator_2bit',
            inputs={'d0': 'fn0', 'd1': 'fn1', 'en': 'tx_valid'},
            outputs={'q0': 'rx_q0', 'q1': 'rx_q1'},
        )

    def flow(self):
        self.host.run()
        self.one = self.run_en | (~self.run_en)
        self.inc.run()
        self.p1 = self.tx_d1 ^ self.inc_c0
        self.fn1 = ~self.p1
        self.rx_reg.run()
