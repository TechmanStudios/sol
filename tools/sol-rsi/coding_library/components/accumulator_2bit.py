from lumina_compiler import LuminaAgent


class Accumulator2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {"d0": "Basin_D0", "d1": "Basin_D1", "en": "Basin_EN"}
        self.outputs = {"q0": "Basin_Q0", "q0bar": "Basin_Q0bar", "q1": "Basin_Q1", "q1bar": "Basin_Q1bar"}
        self.latch0 = self.use_component("gated_d_latch", inputs={"d": "d0", "en": "en"}, outputs={"q": "q0", "qbar": "q0bar"})
        self.latch1 = self.use_component("gated_d_latch", inputs={"d": "d1", "en": "en"}, outputs={"q": "q1", "qbar": "q1bar"})

    def flow(self):
        self.latch0.run()
        self.latch1.run()
