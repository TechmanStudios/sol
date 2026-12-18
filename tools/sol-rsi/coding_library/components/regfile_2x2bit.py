from lumina_compiler import LuminaAgent


class RegFile2x2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {
            'we': 'Basin_WE',
            'waddr': 'Basin_WAddr',
            'wdata0': 'Basin_WD0',
            'wdata1': 'Basin_WD1',
            'raddr': 'Basin_RAddr',
        }
        self.outputs = {
            'rdata0': 'Basin_RD0',
            'rdata1': 'Basin_RD1',
            'm0_0': 'Basin_M0_0',
            'm0_1': 'Basin_M0_1',
            'm1_0': 'Basin_M1_0',
            'm1_1': 'Basin_M1_1',
        }
        self.word0 = self.use_component(
            'accumulator_2bit',
            inputs={'d0': 'wdata0', 'd1': 'wdata1', 'en': 'we0'},
            outputs={'q0': 'm0_0', 'q1': 'm0_1'},
        )
        self.word1 = self.use_component(
            'accumulator_2bit',
            inputs={'d0': 'wdata0', 'd1': 'wdata1', 'en': 'we1'},
            outputs={'q0': 'm1_0', 'q1': 'm1_1'},
        )
        self.rmux0 = self.use_component(
            'multiplexer',
            inputs={'a': 'm0_0', 'b': 'm1_0', 'sel': 'raddr'},
            outputs={'out': 'rdata0'},
        )
        self.rmux1 = self.use_component(
            'multiplexer',
            inputs={'a': 'm0_1', 'b': 'm1_1', 'sel': 'raddr'},
            outputs={'out': 'rdata1'},
        )

    def flow(self):
        self.we0 = self.we & (~self.waddr)
        self.we1 = self.we & self.waddr
        self.word0.run()
        self.word1.run()
        self.rmux0.run()
        self.rmux1.run()
