"""Face position tracking — assigns spatial labels based on x-coordinate."""


class PositionTracker:
    """Assigns position labels (Left, Center-Left, Center-Right, Right) to faces."""

    # Position constants
    LEFT = "left"
    CENTER_LEFT = "center_left"
    CENTER_RIGHT = "center_right"
    RIGHT = "right"

    def assign_positions(self, faces_data, frame_width):
        """
        Assign position labels to each face based on x-coordinate.

        Divides frame into 4 equal zones:
        |  LEFT  | CENTER-LEFT | CENTER-RIGHT |  RIGHT  |
        0       25%           50%            75%       100%

        Args:
            faces_data: List of face dicts with "landmarks" key.
            frame_width: Width of the frame in pixels.

        Returns:
            List of position strings, one per face (same order as input).
        """
        positions = []

        for face in faces_data:
            landmarks = face["landmarks"]

            # Calculate face center x from landmarks
            x_coords = [lm.x for lm in landmarks]
            center_x = sum(x_coords) / len(x_coords)  # Normalized 0-1

            # Assign zone
            if center_x < 0.25:
                positions.append(self.LEFT)
            elif center_x < 0.5:
                positions.append(self.CENTER_LEFT)
            elif center_x < 0.75:
                positions.append(self.CENTER_RIGHT)
            else:
                positions.append(self.RIGHT)

        return positions

    def get_adjacent_faces(self, positions):
        """
        Find pairs of adjacent faces (for contagion detection in Phase 6).

        Args:
            positions: List of position strings from assign_positions().

        Returns:
            List of tuples (face_idx_a, face_idx_b) that are in adjacent zones.
        """
        zone_order = [self.LEFT, self.CENTER_LEFT, self.CENTER_RIGHT, self.RIGHT]
        adjacent_pairs = []

        for i in range(len(positions)):
            for j in range(i + 1, len(positions)):
                zone_i = zone_order.index(positions[i]) if positions[i] in zone_order else -1
                zone_j = zone_order.index(positions[j]) if positions[j] in zone_order else -1

                if zone_i >= 0 and zone_j >= 0 and abs(zone_i - zone_j) <= 1:
                    adjacent_pairs.append((i, j))

        return adjacent_pairs
