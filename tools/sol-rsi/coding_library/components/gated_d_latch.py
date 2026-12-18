from lumina_compiler import LuminaAgent


class GatedDLatchAgent(LuminaAgent):
    def configure(self):
        self.inputs = {"d": "Basin_D", "en": "Basin_EN"}
        self.outputs = {"q": "Basin_Q", "qbar": "Basin_Qbar"}

    def flow(self):
        self.q = (self.en & self.d) | (~self.en & self.q)
        self.qbar = ~self.q
