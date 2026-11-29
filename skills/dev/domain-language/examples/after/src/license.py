SEATS = 2


def activate(key, machine_id, seats_used):
    """활성화: 키로 PC 한 대를 좌석에 올린다."""
    if len(seats_used) >= SEATS:
        raise ValueError("좌석이 모두 찼습니다. 예전 PC를 해제하세요.")
    seats_used.append(machine_id)


def deactivate(machine_id, seats_used):
    """해제: PC를 좌석에서 내려 자리를 비운다."""
    seats_used.remove(machine_id)
