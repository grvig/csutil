from cs2_companion.firewall import fix_command, phone_is_allowed

EXE = r"C:\Apps\Companion.exe"
PUBLIC = {"Public"}


def rule(action: str = "Allow", **changes: str) -> str:
    values = {
        "Action": action,
        "Active": "TRUE",
        "Dir": "In",
        "Protocol": "6",
        "Profile": "Public",
        "App": EXE.lower(),
        "Name": "Companion",
    }
    values |= changes
    joined = "|".join(f"{name}={value}" for name, value in values.items())
    return f"v2.33|{joined}|"


def test_needs_an_active_rule_for_this_program_and_network() -> None:
    assert phone_is_allowed([rule()], EXE, PUBLIC)
    assert not phone_is_allowed([], EXE, PUBLIC)
    assert not phone_is_allowed([rule(App=r"C:\other.exe")], EXE, PUBLIC)
    assert not phone_is_allowed([rule(Active="FALSE")], EXE, PUBLIC)
    assert not phone_is_allowed([rule(Dir="Out")], EXE, PUBLIC)
    assert not phone_is_allowed([rule(Protocol="17")], EXE, PUBLIC)
    assert not phone_is_allowed([rule(Profile="Private")], EXE, PUBLIC)


def test_rule_without_profile_or_protocol_covers_everything() -> None:
    assert phone_is_allowed(
        [f"v2.33|Action=Allow|Active=TRUE|Dir=In|App={EXE}|"], EXE, PUBLIC
    )


def test_block_rule_wins() -> None:
    assert not phone_is_allowed([rule(), rule("Block")], EXE, PUBLIC)


def test_fix_only_opens_the_local_network() -> None:
    command = fix_command(EXE)
    assert f'program="{EXE}"' in command
    assert "remoteip=localsubnet" in command
