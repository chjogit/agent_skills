MAX_SLOTS = 2


def register_pc(key, machine_id, pcs):
    """인증: 키로 PC를 등록한다."""
    if len(pcs) >= MAX_SLOTS:
        raise ValueError("슬롯이 꽉 찼습니다. 다른 PC에서 로그아웃하세요.")
    pcs.append(machine_id)


def remove_pc(machine_id, pcs):
    """반납: PC를 목록에서 삭제한다."""
    pcs.remove(machine_id)
