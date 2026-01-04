from manim import *
from manim_studio import *


class Code(Scene):
    def construct(self):
        super().construct()
        
        hold_on(self, locals())

    def setup_deepness(self):
        super().setup_deepness()
        self.deepness += 1