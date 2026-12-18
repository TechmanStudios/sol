from lumina_compiler import LuminaAgent


class MicroALU2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {
            "op": "Basin_OP",
            "a0": "Basin_A0",
            "b0": "Basin_B0",
            "a1": "Basin_A1",
            "b1": "Basin_B1",
        }
        self.outputs = {
            "xor0": "Basin_XOR0",
            "xor1": "Basin_XOR1",
            "add_s0": "Basin_AddS0",
            "add_c0": "Basin_AddC0",
            "add_s1": "Basin_AddS1",
            "add_cout": "Basin_AddCout",
            "y0": "Basin_Y0",
            "y1": "Basin_Y1",
            "cout": "Basin_Cout",
        }
        self.adder = self.use_component(
            "ripple_adder_2bit",
            inputs={"a0": "a0", "b0": "b0", "a1": "a1", "b1": "b1"},
            outputs={
                "s0": "add_s0",
                "c0": "add_c0",
                "s1": "add_s1",
                "cout": "add_cout",
            },
        )
        self.mux0 = self.use_component(
            "multiplexer",
            inputs={"a": "xor0", "b": "add_s0", "sel": "op"},
            outputs={"out": "y0"},
        )
        self.mux1 = self.use_component(
            "multiplexer",
            inputs={"a": "xor1", "b": "add_s1", "sel": "op"},
            outputs={"out": "y1"},
        )

    def flow(self):
        self.xor0 = self.a0 ^ self.b0
        self.xor1 = self.a1 ^ self.b1
        self.adder.run()
        self.mux0.run()
        self.mux1.run()
        self.cout = self.op & self.add_cout
