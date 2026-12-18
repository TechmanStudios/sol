from lumina_compiler import LuminaAgent


class RippleAdder2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {"a0": "Basin_A0", "b0": "Basin_B0", "a1": "Basin_A1", "b1": "Basin_B1"}
        self.outputs = {"s0": "Basin_S0", "c0": "Basin_C0", "s1": "Basin_S1", "cout": "Basin_Cout"}
        self.ha = self.use_component("half_adder", inputs={"x": "a0", "y": "b0"}, outputs={"sum": "s0", "cout": "c0"})
        self.fa = self.use_component("full_adder", inputs={"x": "a1", "y": "b1", "cin": "c0"}, outputs={"sum": "s1", "cout": "cout"})

    def flow(self):
        self.ha.run()
        self.fa.run()
