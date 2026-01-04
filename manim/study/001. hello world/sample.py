from manim import *

class CodeShowcase(Scene):
    def construct(self):
        # r""" 을 사용하여 내부의 따옴표나 특수문자가 파이썬 인터프리터와 충돌하지 않게 합니다.
        code_content = r"""def hello_world():
    print("Hello, Manim!")
    return True"""

        code = Code(
            code=code_content,
            tab_width=4,
            background="window",
            language="Python",
            insert_line_no=True, # 줄 번호 추가 (선택 사항)
            style="monokai"      # 스타일을 명시적으로 지정 (안정성 확보)
        )

        # 화면 중앙에 배치
        code.move_to(ORIGIN)

        # 애니메이션 실행
        self.play(Write(code))
        self.wait(2)
        self.play(FadeOut(code))