from lumina_compiler import LuminaAgent


class RegFile4x2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {
            'we': 'Basin_WE',
            'waddr0': 'Basin_WA0',
            'waddr1': 'Basin_WA1',
            'wdata0': 'Basin_WD0',
            'wdata1': 'Basin_WD1',
            'raddr0': 'Basin_RA0',
            'raddr1': 'Basin_RA1',
        }
        self.outputs = {
            'rdata0': 'Basin_RD0',
            'rdata1': 'Basin_RD1',
            'm0_0': 'Basin_M0_0',
            'm0_1': 'Basin_M0_1',
            'm1_0': 'Basin_M1_0',
            'm1_1': 'Basin_M1_1',
            'm2_0': 'Basin_M2_0',
            'm2_1': 'Basin_M2_1',
            'm3_0': 'Basin_M3_0',
            'm3_1': 'Basin_M3_1',
        }
        self.bank0 = self.use_component(
            'regfile_2x2bit',
            inputs={
                'we': 'we_lo',
                'waddr': 'waddr0',
                'wdata0': 'wdata0',
                'wdata1': 'wdata1',
                'raddr': 'raddr0',
            },
            outputs={
                'rdata0': 'lo_rd0',
                'rdata1': 'lo_rd1',
                'm0_0': 'm0_0',
                'm0_1': 'm0_1',
                'm1_0': 'm1_0',
                'm1_1': 'm1_1',
            },
        )
        self.bank1 = self.use_component(
            'regfile_2x2bit',
            inputs={
                'we': 'we_hi',
                'waddr': 'waddr0',
                'wdata0': 'wdata0',
                'wdata1': 'wdata1',
                'raddr': 'raddr0',
            },
            outputs={
                'rdata0': 'hi_rd0',
                'rdata1': 'hi_rd1',
                'm0_0': 'm2_0',
                'm0_1': 'm2_1',
                'm1_0': 'm3_0',
                'm1_1': 'm3_1',
            },
        )
        self.rmux0 = self.use_component(
            'multiplexer',
            inputs={'a': 'lo_rd0', 'b': 'hi_rd0', 'sel': 'raddr1'},
            outputs={'out': 'rdata0'},
        )
        self.rmux1 = self.use_component(
            'multiplexer',
            inputs={'a': 'lo_rd1', 'b': 'hi_rd1', 'sel': 'raddr1'},
            outputs={'out': 'rdata1'},
        )

    def flow(self):
        self.we_lo = self.we & (~self.waddr1)
        self.we_hi = self.we & self.waddr1
        self.bank0.run()
        self.bank1.run()
        self.rmux0.run()
        self.rmux1.run()
