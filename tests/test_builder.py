import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pose_prompt import options  # noqa: E402
from pose_prompt.builder import build_instruction, build_multi_prompt, build_person, build_prompt, choices, edit_area  # noqa: E402


class BuildPromptTest(unittest.TestCase):
    def test_full_example(self):
        v = {
            "gender": "woman", "subject": "a young woman",
            "pose_count": 1, "pose_1": "standing",
            "expression_count": 1, "expression_1": "gentle smile",
            "face_direction": "turned slightly left", "body_direction": "front",
            "shot": "medium shot", "angle": "low angle",
            "light_count": 1, "light_1_position": "right side", "light_1_quality": "soft",
        }
        self.assertEqual(
            build_prompt(v),
            "A young woman, smiling gently, standing upright, "
            "her face turned slightly toward the left of the frame, her body facing the camera. "
            "Medium shot from a low angle. "
            "Soft diffused light coming from the right side of the frame.",
        )

    def test_nothing_selected(self):
        self.assertEqual(build_prompt({"gender": "man"}), "A man.")

    def test_multiple_poses_and_pronoun(self):
        v = {
            "gender": "man", "pose_count": 3,
            "pose_1": "standing", "pose_2": "waving", "pose_3": "looking back",
            "expression_count": 2, "expression_1": "tongue", "expression_2": "big smile",
            "body_direction": "side left",
        }
        self.assertEqual(
            build_prompt(v),
            "A man, sticking his tongue out and with a big bright smile, "
            "standing upright, waving one hand and looking back over shoulder, "
            "his body in side view, facing the left side of the frame.",
        )

    def test_hidden_slots_are_ignored(self):
        v = {"pose_count": 1, "pose_1": "walking", "pose_2": "running"}
        self.assertEqual(build_prompt(v), "A woman, walking forward.")

    def test_multiple_lights_and_partial(self):
        v = {
            "gender": "person", "light_count": 2,
            "light_1_position": "backlight", "light_1_quality": "none",
            "light_2_position": "none", "light_2_quality": "neon",
            "angle": "high angle", "extra": "city street at night",
        }
        self.assertEqual(
            build_prompt(v),
            "A person. Shot from a high angle. Light coming from behind the subject. "
            "Colorful neon light. City street at night.",
        )

    def test_random_is_reproducible(self):
        v = {"pose_count": 2, "pose_1": "random", "pose_2": "random", "expression_1": "random"}
        a = build_prompt(v, seed=42)
        self.assertEqual(a, build_prompt(v, seed=42))
        results = {build_prompt(v, seed=s) for s in range(20)}
        self.assertGreater(len(results), 1)
        self.assertNotIn("random", a)

    def test_choices_start_with_none_and_random(self):
        self.assertEqual(choices(options.POSES)[:2], ["none", "random"])

    def test_labels_are_unique_across_none_random(self):
        for cat in (options.POSES, options.EXPRESSIONS, options.FACE_DIRECTIONS,
                    options.BODY_DIRECTIONS, options.SHOTS, options.ANGLES,
                    options.LIGHT_POSITIONS, options.LIGHT_QUALITIES,
                    options.OUTFITS, options.OUTFIT_COLORS, options.HAIR_LENGTHS,
                    options.HAIR_COLORS, options.HAIR_STYLES, options.MAKEUP,
                    options.GLASSES, options.AGES, options.TANS,
                    options.EYE_COLORS, options.BACKGROUNDS,
                    options.SKIN_TEXTURES, options.QUALITIES, options.SKIN_COLORS):
            self.assertNotIn("none", cat)
            self.assertNotIn("random", cat)


class MultiPersonTest(unittest.TestCase):
    def test_two_people_with_positions(self):
        a = build_person({"gender": "woman", "pose_1": "standing", "expression_1": "big smile"})
        b = build_person({"gender": "man", "pose_1": "sitting on chair", "body_direction": "three-quarter left"})
        self.assertEqual(a, "a woman, with a big bright smile, standing upright")
        out = build_multi_prompt(
            [(a, "left"), (b, "right")],
            {"shot": "medium shot", "light_count": 1, "light_1_quality": "golden hour",
             "extra": "they are in a park"},
        )
        self.assertEqual(
            out,
            "Two people in the frame. "
            "On the left of the frame, a woman, with a big bright smile, standing upright. "
            "On the right of the frame, a man, sitting on a chair, "
            "his body angled three-quarters toward the left of the frame. "
            "Medium shot. Warm golden-hour sunlight. They are in a park.",
        )

    def test_single_person_no_count_and_no_position(self):
        a = build_person({"gender": "girl"})
        self.assertEqual(build_multi_prompt([(a, "none")], {}), "A girl.")


class OutfitTest(unittest.TestCase):
    def test_outfit_dropdown_and_color(self):
        v = {"gender": "woman", "outfit": "knit sweater", "outfit_color": "red", "pose_1": "standing"}
        self.assertEqual(build_person(v), "a woman wearing a knit sweater in red, standing upright")

    def test_outfit_text_overrides(self):
        v = {"gender": "man", "outfit": "kimono", "outfit_text": "a plaid shirt and denim shorts"}
        self.assertEqual(build_person(v), "a man wearing a plaid shirt and denim shorts")
        v["outfit_text"] = "wearing a tuxedo"
        self.assertEqual(build_person(v), "a man wearing a tuxedo")

    def test_distinct_outfits_sentence(self):
        a = build_person({"gender": "woman", "outfit": "summer dress", "outfit_color": "white"})
        b = build_person({"gender": "man", "outfit": "leather jacket"})
        self.assertEqual(
            build_multi_prompt([(a, "left"), (b, "right")], {}, distinct_outfits=True),
            "Two people in the frame. Each person wears a different outfit. "
            "On the left of the frame, a woman wearing a light summer dress in white. "
            "On the right of the frame, a man wearing a leather jacket.",
        )


class HairTest(unittest.TestCase):
    def test_all_three(self):
        v = {"hair_length": "long", "hair_style": "wavy", "hair_color": "black", "pose_1": "standing"}
        self.assertEqual(build_person(v), "a woman with long wavy black hair, standing upright")

    def test_style_after_and_outfit(self):
        v = {"hair_length": "long", "hair_style": "ponytail", "hair_color": "blonde",
             "outfit": "school uniform"}
        self.assertEqual(
            build_person(v),
            "a woman with long blonde hair tied in a ponytail, wearing a school uniform",
        )

    def test_style_only(self):
        self.assertEqual(build_person({"gender": "boy", "hair_style": "curly"}), "a boy with curly hair")
        self.assertEqual(build_person({"hair_style": "bun"}), "a woman with hair tied up in a bun")


class MakeupTest(unittest.TestCase):
    def test_makeup_after_hair_and_outfit(self):
        v = {"hair_length": "long", "hair_color": "brown", "outfit": "summer dress",
             "makeup": "heavy", "pose_1": "standing"}
        self.assertEqual(
            build_person(v),
            "a woman with long brown hair, wearing a light summer dress, "
            "with heavy, bold makeup, standing upright",
        )

    def test_makeup_alone_and_pronoun(self):
        self.assertEqual(build_person({"makeup": "no makeup"}), "a woman with a bare face and no makeup")
        self.assertEqual(build_person({"gender": "man", "makeup": "rosy cheeks"}),
                         "a man with rosy pink blush on his cheeks")


class BackViewTest(unittest.TestCase):
    def test_back_view_comes_first(self):
        v = {"pose_1": "kneeling", "face_direction": "facing away", "body_direction": "back"}
        self.assertEqual(
            build_prompt(v),
            "Rear view of a woman, her back turned to the camera, seen from directly behind, "
            "her face turned away from the camera and completely hidden, "
            "only the back of her head visible, kneeling.",
        )

    def test_multi_position_with_back_view(self):
        a = build_person({"gender": "man", "body_direction": "back"})
        self.assertEqual(build_multi_prompt([(a, "left")], {}),
                         "On the left of the frame, rear view of a man, his back turned to the camera, "
                         "seen from directly behind.")


class ExpressionOrderTest(unittest.TestCase):
    def test_expression_before_hair_and_outfit(self):
        v = {"expression_1": "big smile", "hair_length": "short", "hair_color": "black",
             "outfit": "knit sweater", "pose_1": "standing"}
        self.assertEqual(
            build_person(v),
            "a woman, with a big bright smile, with short black hair, "
            "wearing a knit sweater, standing upright",
        )

    def test_expression_only_with_outfit(self):
        v = {"expression_1": "sad", "outfit": "kimono"}
        self.assertEqual(build_person(v),
                         "a woman, with a sad expression, wearing a traditional Japanese kimono")


class GlassesTest(unittest.TestCase):
    def test_glasses_after_outfit(self):
        v = {"hair_length": "short", "outfit": "knit sweater", "glasses": "round frame", "pose_1": "standing"}
        self.assertEqual(build_person(v),
                         "a woman with short hair, wearing a knit sweater, "
                         "wearing round-framed glasses, standing upright")

    def test_glasses_alone_and_pronoun(self):
        self.assertEqual(build_person({"gender": "man", "glasses": "reading glasses"}),
                         "a man wearing reading glasses perched low on his nose")


class AgeTest(unittest.TestCase):
    def test_age_after_noun(self):
        v = {"age": "40s", "hair_length": "short", "pose_1": "standing"}
        self.assertEqual(build_person(v), "a woman in her forties with short hair, standing upright")

    def test_age_pronoun_and_girl_becomes_woman(self):
        self.assertEqual(build_person({"gender": "man", "age": "60s"}), "a man in his sixties")
        self.assertEqual(build_person({"gender": "girl", "age": "20s"}), "a woman in her twenties")
        self.assertEqual(build_person({"gender": "person", "age": "30s"}), "a person in their thirties")


class TanTest(unittest.TestCase):
    def test_tan_after_hair_before_outfit(self):
        v = {"hair_length": "long", "tan": "4 deep tan", "outfit": "swimsuit"}
        self.assertEqual(build_person(v),
                         "a woman with long hair, with deeply tanned bronze skin, wearing a swimsuit")

    def test_tan_alone(self):
        self.assertEqual(build_person({"tan": "1 fair (no tan)", "outfit": "kimono"}),
                         "a woman with fair, untanned skin, wearing a traditional Japanese kimono")


class AgeValueTest(unittest.TestCase):
    def test_exact_age(self):
        self.assertEqual(build_person({"age_value": 45, "age": "20s"}), "a 45-year-old woman")
        self.assertEqual(build_person({"gender": "boy", "age_value": 30}), "a 30-year-old man")
        self.assertEqual(build_person({"age_value": 82}), "an 82-year-old woman")

    def test_zero_uses_dropdown_and_minimum(self):
        self.assertEqual(build_person({"age_value": 0, "age": "50s"}), "a woman in her fifties")
        self.assertEqual(build_person({"age_value": 12}), "an 18-year-old woman")

    def test_custom_subject(self):
        self.assertEqual(build_person({"subject": "Japanese woman", "age_value": 52}),
                         "Japanese woman aged 52")


class EyeColorTest(unittest.TestCase):
    def test_eyes_after_hair_and_tan(self):
        v = {"hair_color": "black", "tan": "4.5 dark tan", "eye_color": "green"}
        self.assertEqual(build_person(v),
                         "a woman with black hair, with dark, heavily tanned brown skin, "
                         "with green irises")

    def test_eyes_alone(self):
        self.assertEqual(build_person({"eye_color": "blue", "glasses": "round frame"}),
                         "a woman with blue irises, wearing round-framed glasses")


class EthnicityTest(unittest.TestCase):
    def test_before_noun_and_at_end(self):
        v = {"ethnicity": "Japanese", "glasses": "round frame"}
        self.assertEqual(build_person(v),
                         "a Japanese woman wearing round-framed glasses, "
                         "with distinctly Japanese facial features")

    def test_article_and_age(self):
        self.assertTrue(build_person({"ethnicity": "Indian"}).startswith("an Indian woman"))
        self.assertTrue(build_person({"ethnicity": "Korean", "age_value": 45})
                        .startswith("a 45-year-old Korean woman"))
        self.assertTrue(build_person({"ethnicity": "Thai", "gender": "girl", "age": "20s"})
                        .startswith("a Thai woman in her twenties"))

    def test_custom_subject(self):
        self.assertEqual(build_person({"ethnicity": "Japanese", "subject": "office worker"}),
                         "Japanese office worker, with distinctly Japanese facial features")

    def test_back_view_skips_features(self):
        out = build_person({"ethnicity": "Japanese", "body_direction": "back"})
        self.assertNotIn("facial features", out)


class BackgroundTest(unittest.TestCase):
    def test_background_after_person(self):
        out = build_prompt({"background": "kitchen", "shot": "medium shot"})
        self.assertEqual(out, "A woman. Set in a home kitchen with counters and cabinets. "
                              "Medium shot.")

    def test_background_multi(self):
        out = build_multi_prompt([("a woman", "left"), ("a man", "right")],
                                 {"background": "beach"})
        self.assertIn("Set on a sandy beach with the ocean behind.", out)


class SkinQualityTest(unittest.TestCase):
    def test_skin_after_glasses(self):
        v = {"gender": "man", "glasses": "round frame", "skin_texture": "smooth (soft wrinkles)"}
        self.assertEqual(build_person(v),
                         "a man wearing round-framed glasses, with smooth skin, "
                         "his wrinkles softened and barely visible")

    def test_quality_last(self):
        out = build_prompt({"shot": "full body", "extra": "Soft colors", "quality": "raw photo + 8k"})
        self.assertTrue(out.endswith("Soft colors. RAW photo, 8k resolution, ultra detailed, sharp focus."))


class SkinColorTest(unittest.TestCase):
    def test_skin_color_after_hair(self):
        v = {"hair_color": "black", "skin_color": "olive", "eye_color": "green"}
        self.assertEqual(build_person(v),
                         "a woman with black hair, with olive skin, with green irises")

    def test_skin_color_alone(self):
        self.assertEqual(build_person({"skin_color": "fair"}), "a woman with fair skin")


class EditInstructionTest(unittest.TestCase):
    KEEP = " Keep everything else exactly the same."

    def test_nothing_chosen_is_empty(self):
        self.assertEqual(build_instruction({"gender": "woman", "expression": "none"}), "")

    def test_expression_and_direction(self):
        v = {"gender": "man", "expression": "big smile", "face_direction": "turned slightly left"}
        self.assertEqual(build_instruction(v),
                         "Show the man with a big bright smile, with his face turned slightly "
                         "toward the left of the frame." + self.KEEP)

    def test_one_sentence_per_change(self):
        v = {"subject": "the woman on the left", "hair_length": "long", "hair_color": "black",
             "outfit": "knit sweater", "outfit_color": "red", "glasses": "no glasses (remove)",
             "eye_color": "green", "background": "kitchen", "light_quality": "soft",
             "keep_rest": False}
        self.assertEqual(build_instruction(v),
                         "Change what the woman on the left is wearing to a knit sweater in red. "
                         "Show the woman on the left without glasses. "
                         "Give the woman on the left long black hair. "
                         "Give the woman on the left green irises. "
                         "Change the background so that the woman on the left is in a home kitchen "
                         "with counters and cabinets. Change the lighting to soft diffused light.")

    def test_own_instruction_goes_first(self):
        v = {"instruction": "Remove the cup from the table", "light_position": "left side"}
        self.assertEqual(build_instruction(v),
                         "Remove the cup from the table. Change the lighting to light coming "
                         "from the left side of the frame." + self.KEEP)

    def test_every_label_makes_a_clean_sentence(self):
        for slot, category in (("expression", options.EXPRESSIONS), ("pose", options.POSES),
                               ("makeup", options.MAKEUP), ("glasses", options.EDIT_GLASSES),
                               ("tan", options.TANS), ("hair_style", options.HAIR_STYLES),
                               ("skin_texture", options.SKIN_TEXTURES),
                               ("eye_color", options.EYE_COLORS)):
            for label in category:
                text = build_instruction({"gender": "man", slot: label, "keep_rest": False})
                self.assertRegex(text, r"^(Show|Give) the man (?!with with).+\.$")
                self.assertNotRegex(text, r"\bher\b|  |Give the man with")


class EditAreaTest(unittest.TestCase):
    def test_follows_the_chosen_items(self):
        self.assertEqual(edit_area({"expression": "big smile", "makeup": "none"}), "face")
        self.assertEqual(edit_area({"expression": "big smile", "hair_color": "black"}), "face, hair")
        self.assertEqual(edit_area({"outfit_text": "a red coat"}), "clothes:4, arm:2, leg:2")
        self.assertEqual(edit_area({"expression": "random", "hair_length": "long"}), "person")

    def test_wide_edits_use_the_whole_picture(self):
        self.assertEqual(edit_area({"expression": "big smile", "background": "kitchen"}), "")
        self.assertEqual(edit_area({"instruction": "Remove the cup."}), "")

    def test_own_words_win(self):
        self.assertEqual(edit_area({"instruction": "Remove the cup.", "area": " cup "}), "cup")


class FullLengthShotTest(unittest.TestCase):
    def test_opens_the_prompt(self):
        for shot in ("full body", "wide shot"):
            out = build_prompt({"shot": shot, "angle": "low angle", "expression_1": "big smile"})
            self.assertTrue(out.startswith(options.SHOTS[shot] + ". A woman, "), out)
            self.assertTrue(out.endswith("above the head and below the feet. Shot from a low angle."), out)
            self.assertEqual(out.count(options.SHOTS[shot]), 1)

    def test_covers_everyone(self):
        out = build_multi_prompt([("a woman", "left"), ("a man", "right")], {"shot": "wide shot"})
        self.assertTrue(out.startswith("Wide full-length shot"), out)
        self.assertIn("every person's whole body from head to toe", out)

    def test_other_shots_stay_after_the_person(self):
        self.assertEqual(build_prompt({"shot": "bust shot", "angle": "low angle"}),
                         "A woman. Bust shot from a low angle.")


if __name__ == "__main__":
    unittest.main()
