# Faces and pictures – made with Emkay Blocks (https://blocks.emkay.ai).
# The blocks are in blocks.json in the repository; open it in Emkay Blocks to change them.
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill


def _face(skill, face, colourway):
    """Give Emkay another face (and colours) – Emkay's face, ovos-gui-visage. The face it had is kept for *own face*."""
    import time
    from ovos_bus_client.message import Message
    if not hasattr(skill, "_face_before"):
        state = skill.bus.wait_for_response(Message("visage.face.get"), "visage.face.state", timeout=2)
        current = state.data if state else {}
        skill._face_before = {k: current[k] for k in ("eyes", "mouth", "mouthSize", "backdrop", "colours") if current.get(k)}
    # Visage saves every change: at most two a second, so a loop can't wear out its config file
    wait = getattr(skill, "_face_at", 0) + 0.5 - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    skill._face_at = time.monotonic()
    change = {"preset": face}
    if colourway:
        change["colours"] = colourway
    skill.bus.emit(Message("visage.face.set", change))


def _sound(skill, sound):
    """Play a sound from the little library, and wait while it sounds – on Emkay's synth (ovos-phal-plugin-midi)."""
    import time
    from ovos_bus_client.message import Message
    # (instrument, [(seconds after the start, note, length)])
    sounds = {
        "ding": (14, [(0, 84, 0.8)]),                                                  # tubular bell
        "fanfare": (56, [(0, 67, 0.15), (0.15, 72, 0.15), (0.3, 76, 0.15), (0.45, 79, 0.6)]),   # trumpet
        "oops": (57, [(0, 60, 0.25), (0.25, 56, 0.5)]),                                # trombone
        "level_up": (80, [(0, 72, 0.1), (0.1, 76, 0.1), (0.2, 79, 0.1), (0.3, 84, 0.3)]),     # square lead
        "magic": (8, [(0, 84, 0.1), (0.08, 88, 0.1), (0.16, 91, 0.1), (0.24, 96, 0.4)]),      # celesta
        "doorbell": (14, [(0, 76, 0.5), (0.5, 72, 0.8)]),
    }
    program, notes = sounds.get(sound, sounds["ding"])
    events = [["program", 0, 1, program]] + [["note", at, 1, note, 100, length] for at, note, length in notes]
    skill.bus.emit(Message("ovos.midi.events", {"source": skill.skill_id, "at": time.time() + 0.25, "events": events}))
    time.sleep(max(at + length for at, _, length in notes))


def _show_emoji(skill, picture):
    """Show an emoji, big, on the screen."""
    skill.gui.show_text(picture)


def _wait(skill, seconds):
    """Wait a little before the next block."""
    import time
    time.sleep(float(seconds or 0))


def _clear_screen(skill):
    """Take away what the skill shows on the screen: back to the face."""
    skill.gui.release()


def _face_parts(skill, eyes, mouth, size, backdrop):
    """Build Emkay's face from parts – eyes, mouth, mouth size, backdrop (visage.face.set). The face it had is kept for *own face*."""
    import time
    from ovos_bus_client.message import Message
    if not hasattr(skill, "_face_before"):
        state = skill.bus.wait_for_response(Message("visage.face.get"), "visage.face.state", timeout=2)
        current = state.data if state else {}
        skill._face_before = {k: current[k] for k in ("eyes", "mouth", "mouthSize", "backdrop", "colours") if current.get(k)}
    # Visage saves every change: at most two a second, so a loop can't wear out its config file
    wait = getattr(skill, "_face_at", 0) + 0.5 - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    skill._face_at = time.monotonic()
    skill.bus.emit(Message("visage.face.set", {"eyes": eyes, "mouth": mouth, "mouthSize": size, "backdrop": backdrop}))


def _face_colours(skill, eyes, mouth):
    """Colours of your own for Emkay's eyes and mouth (visage.face.set with colour tokens). The face it had is kept for *own face*."""
    import time
    from ovos_bus_client.message import Message
    hexes = {"red": "#FF4040", "orange": "#FF9A2E", "yellow": "#FFE14A", "green": "#4CDB6A", "turquoise": "#2EE6D6",
             "blue": "#4A9BFF", "purple": "#A970FF", "pink": "#FF6FC8", "white": "#F2F2F2"}
    eye, mouth_colour = hexes.get(eyes, hexes["blue"]), hexes.get(mouth, hexes["white"])
    dim = "#" + "".join(f"{int(eye[i:i + 2], 16) * 2 // 5:02X}" for i in (1, 3, 5))   # the eye's own colour, darker
    if not hasattr(skill, "_face_before"):
        state = skill.bus.wait_for_response(Message("visage.face.get"), "visage.face.state", timeout=2)
        current = state.data if state else {}
        skill._face_before = {k: current[k] for k in ("eyes", "mouth", "mouthSize", "backdrop", "colours") if current.get(k)}
    # Visage saves every change: at most two a second, so a loop can't wear out its config file
    wait = getattr(skill, "_face_at", 0) + 0.5 - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    skill._face_at = time.monotonic()
    skill.bus.emit(Message("visage.face.set", {"colours": {"eye": eye, "eyeDim": dim, "accent": eye, "led": eye,
                                                            "mouth": mouth_colour, "matrix": mouth_colour}}))


def _own_face(skill):
    """Emkay's own face again: the one it had before the skill changed it."""
    from ovos_bus_client.message import Message
    before = getattr(skill, "_face_before", None)
    if before:
        skill.bus.emit(Message("visage.face.set", before))
        del skill._face_before


def _face_picker(skill):
    """Open Visage's face picker on the screen, to choose Emkay's face (visage.face.picker)."""
    from ovos_bus_client.message import Message
    skill.bus.emit(Message("visage.face.picker"))


def _camera_show(skill):
    """Take a picture with the device's camera and show it on the screen."""
    from ovos_bus_client.message import Message
    answer = skill.bus.wait_for_response(Message("ovos.phal.camera.get"), "ovos.phal.camera.get.response", timeout=15)
    frame = answer.data.get("b64_frame") if answer else None
    if frame:
        # as gui.show_image does – which only takes a file or an http address, not a data: URI
        skill.gui["image"], skill.gui["title"], skill.gui["caption"] = f"data:image/jpeg;base64,{frame}", None, None
        skill.gui["fill"], skill.gui["background_color"] = "PreserveAspectFit", None
        skill.gui.show_page("SYSTEM_ImageFrame", override_idle=30)


class FacesAndPicturesSkill(OVOSSkill):
    @intent_handler("be_a_robot.intent")
    def handle_be_a_robot(self, message):
        _face(self, "robot", "ember")
        _sound(self, "level_up")
        self.speak_dialog("say_1")

    @intent_handler("show_me_a_star.intent")
    def handle_show_me_a_star(self, message):
        _show_emoji(self, "⭐")
        _sound(self, "magic")
        self.speak_dialog("say_2")
        _wait(self, 3)
        _clear_screen(self)

    @intent_handler("be_a_monster.intent")
    def handle_be_a_monster(self, message):
        _face_parts(self, "pixel", "bars", "large", "none")
        _face_colours(self, "green", "purple")
        self.speak_dialog("say_3")

    @intent_handler("be_yourself.intent")
    def handle_be_yourself(self, message):
        _own_face(self)
        self.speak_dialog("say_4")

    @intent_handler("let_me_choose_your_face.intent")
    def handle_let_me_choose_your_face(self, message):
        self.speak_dialog("say_5")
        _face_picker(self)

    @intent_handler("take_a_picture_of_me.intent")
    def handle_take_a_picture_of_me(self, message):
        self.speak_dialog("say_6")
        _camera_show(self)
        self.speak_dialog("say_7")
