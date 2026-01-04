from manim import *

class LexicalAnalysis(Scene):
    def construct(self):
        self.camera.background_color = "#1A1F26"
        # 1. 대상 소스 코드
        source_code = "print('hello, world!')"
        
        # 2. 레이아웃 설정: 상단(소스코드), 중단(어휘 분석기), 하단(토큰 리스트)
        code = Code(
            code=source_code,
            language="python",
            background="window",
            tab_width=4,
            font="Monospace",
            style="monokai"
        )

        # 새로운 어휘 분석기(함수 상자) 생성
        main_body = RoundedRectangle(width=5, height=2.5, corner_radius=0.5, color=BLUE_D, fill_color=BLACK, fill_opacity=0.8)
        
        def create_gear(radius=0.4, num_teeth=10, inner_radius_ratio=0.5, tooth_height_ratio=0.2, color=DARK_GREY):
            gear = VGroup()
            annulus = Annulus(
                inner_radius=radius * inner_radius_ratio,
                outer_radius=radius,
                color=color,
                fill_opacity=1
            )
            gear.add(annulus)
            
            tooth_width = 2 * PI * radius / (num_teeth * 2)
            
            for i in range(num_teeth):
                angle = i * (2 * PI / num_teeth)
                tooth = Rectangle(
                    width=tooth_width,
                    height=radius * tooth_height_ratio,
                    color=color,
                    fill_opacity=1
                ).move_to(
                    (radius + radius * tooth_height_ratio / 2) * (np.cos(angle)*RIGHT + np.sin(angle)*UP)
                ).rotate(angle)
                gear.add(tooth)
            
            return gear

        gear1 = create_gear(radius=0.4, num_teeth=8, color=DARK_GREY).shift(main_body.get_center() + LEFT*1.5 + UP*0.5)
        gear2 = create_gear(radius=0.25, num_teeth=6, color=GREY).shift(main_body.get_center() + LEFT*1.1 + DOWN*0.2)
        gear3 = create_gear(radius=0.3, num_teeth=7, color=GREY_BROWN).shift(main_body.get_center() + RIGHT*1.2 + UP*0.3)
        
        status_light = Circle(radius=0.1, color=RED, fill_opacity=1).shift(main_body.get_corner(UR) + LEFT*0.5 + DOWN*0.5)

        analyzer_label = Text("Lexical Analyzer", font_size=28)
        background_rect = RoundedRectangle(
            height=analyzer_label.height + 0.2,
            width=analyzer_label.width + 0.4,
            corner_radius=0.2,
            color=BLACK,
            fill_color=BLACK,
            fill_opacity=0.5
        ).move_to(analyzer_label.get_center())
        analyzer_with_bg = VGroup(background_rect, analyzer_label).move_to(main_body.get_center())

        input_funnel = Polygon(
            LEFT*0.5 + UP*0.5, RIGHT*0.5 + UP*0.5, DOWN*0.5,
            color=GREEN, fill_color=GREEN, fill_opacity=0.5
        ).scale(0.5).next_to(main_body, UP, buff=0.2)
        
        output_pipe = Polygon(
            UP * np.sqrt(3)/2, LEFT*0.5, RIGHT*0.5,
            color=ORANGE, fill_color=ORANGE, fill_opacity=0.5
        ).scale(0.5).next_to(main_body, DOWN, buff=0.2)

        input_label = Text("Input", font_size=20).next_to(input_funnel, UP, buff=0.2)
        output_label = Text("Output", font_size=20).next_to(output_pipe, DOWN, buff=0.2)
        
        scanner = VGroup(main_body, gear1, gear2, gear3, status_light, analyzer_with_bg, input_funnel, output_pipe, input_label, output_label)

        main_layout = VGroup(code, scanner).arrange(DOWN, buff=1.5).move_to(UP*3)
        
        token_list_title = Text("Generated Tokens", font_size=28).next_to(main_layout, DOWN, buff=1)
        token_list = VGroup().next_to(token_list_title, DOWN, buff=0.2)

        # 초기 화면 구성
        self.play(Write(main_layout), Write(token_list_title))
        self.wait(1)
        
        # 3. 토큰 데이터 정의
        tokens = [
            {"text": "print", "type": "IDENTIFIER", "color": BLUE, "start": 0, "end": 5},
            {"text": "(", "type": "LEFT_PAREN", "color": WHITE, "start": 5, "end": 6},
            {"text": "'hello, world!'", "type": "STRING", "color": GREEN, "start": 6, "end": 21},
            {"text": ")", "type": "RIGHT_PAREN", "color": WHITE, "start": 21, "end": 22},
        ]
        
        # 4. 토큰 분석 애니메이션
        code_chars = code.code[0]
        
        for token in tokens:
            start_idx, end_idx = token['start'], token['end']
            source_token_mobject = VGroup(*code_chars[start_idx:end_idx])
            
            # 1. 소스코드에서 토큰 복사 및 스캐너의 Input으로 이동
            moving_token = source_token_mobject.copy()
            self.play(
                moving_token.animate.move_to(input_funnel.get_center()).set_opacity(0),
                FadeOut(source_token_mobject, scale=1.2),
                run_time=0.8
            )
            self.remove(moving_token) # To ensure it's gone from the scene

            # 2. 스캐너 처리 중 애니메이션 (기어 회전 및 상태등 점멸)
            self.play(
                Rotate(gear1, angle=PI, rate_func=linear),
                Rotate(gear2, angle=-PI*1.5, rate_func=linear),
                Rotate(gear3, angle=PI*2, rate_func=linear),
                status_light.animate.set_color(GREEN),
                run_time=0.5
            )
            self.play(
                status_light.animate.set_color(RED),
            )

            # 3. 생성된 토큰 Mobject 생성 및 리스트로 이동
            new_token_text = Text(f"'{token['text']}'", color=token['color'], font_size=36)
            new_token_type = Text(f"({token['type']})", color=GREY, font_size=30)
            new_token = VGroup(new_token_text, new_token_type).arrange(RIGHT, buff=0.2)

            token_list.add(new_token)
            token_list.arrange(DOWN, buff=0.3).center().next_to(token_list_title, DOWN, buff=0.2)
            
            target_pos = new_token.get_center()
            
            new_token.move_to(output_pipe.get_center())
            new_token.set_opacity(0)
            
            self.play(
                new_token.animate.move_to(target_pos).set_opacity(1),
                run_time=0.8,
                rate_func=smooth
            )
            self.wait(0.5)

        self.wait(2)
