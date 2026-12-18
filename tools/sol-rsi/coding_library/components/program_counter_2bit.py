from lumina_compiler import LuminaAgent


class ProgramCounter2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {
            'en': 'Basin_EN',
            'load_branch': 'Basin_LoadBranch',
            'target0': 'Basin_T0',
            'target1': 'Basin_T1',
        }
        self.outputs = {
            'pc0': 'Basin_PC0',
            'pc1': 'Basin_PC1',
        }
        self.ha0 = self.use_component(
            'half_adder',
            inputs={'x': 'pc0', 'y': 'one'},
            outputs={'sum': 'inc0', 'cout': 'c0'},
        )
        self.mux0 = self.use_component(
            'multiplexer',
            inputs={'a': 'inc0', 'b': 'target0', 'sel': 'load_branch'},
            outputs={'out': 'next0'},
        )
        self.mux1 = self.use_component(
            'multiplexer',
            inputs={'a': 'inc1', 'b': 'target1', 'sel': 'load_branch'},
            outputs={'out': 'next1'},
        )
        self.reg = self.use_component(
            'accumulator_2bit',
            inputs={'d0': 'next0', 'd1': 'next1', 'en': 'en'},
            outputs={'q0': 'pc0', 'q1': 'pc1'},
        )

    def flow(self):
        one = self.pc0 | (~self.pc0)
        self.ha0.run()
        inc1 = self.pc1 ^ c0
        self.mux0.run()
        self.mux1.run()
        self.reg.run()
