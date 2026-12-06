"""Create labelled archived desk metadata with bench-dependent channel mappings."""


def history():
    for meeting in range(1, 13):
        layout = "round" if meeting % 2 else "bench"
        for item in range(18):
            channel_no = item % 3
            zone_no = (item // 3) % 2
            seat_no = (channel_no + int(layout == "bench")) % 3
            # Desk corrections preserve realistic disagreement with nominal channels.
            if item == (meeting % 6) + 12:
                seat_no = (seat_no + 1) % 3
            yield (
                f"DESK-{meeting:02d}-{item:02d}", f"HIST-{meeting:02d}", layout,
                "motion" if (item + meeting) % 2 else "hearing",
                f"CH-{channel_no + 1:02d}", ("north", "south")[zone_no], f"A-{seat_no + 1:02d}",
            )
