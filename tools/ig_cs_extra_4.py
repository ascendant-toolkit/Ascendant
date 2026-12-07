"""IGCSE CS questions that fill topic gaps found on lesson pages. Appended to the earlier batches. See ig_cs_extra.py."""

DATA = {
    "ig-cs-data-storage": [
        ("Describe", "Describe how data is stored on and read from a magnetic hard disk drive.",
         "Platters, tracks and sectors, read/write head.",
         ["Data is stored on platters that spin",
          "The surface of a platter is divided into tracks and sectors",
          "A read/write head on an arm moves across the platter to the required track",
          "Electromagnets in the head magnetise tiny areas in one of two directions, representing 1 or 0",
          "To read, the head detects the direction of magnetisation, which is converted back into binary data"],
         "Saying a laser reads the disk. Lasers are used in optical storage."),
        ("Describe", "Describe how data is stored in solid-state (flash) storage.",
         "Transistors and trapped charge, no moving parts.",
         ["It uses NAND or NOR flash memory, with no moving parts",
          "Data is held using transistors that have a control gate and a floating gate",
          "Electrons are trapped in, or removed from, the floating gate",
          "The presence or absence of charge represents a 0 or a 1, and it is kept when the power is off"],
         "Saying that data is lost when the power is switched off. Flash memory is non-volatile."),
    ],
}
