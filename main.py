from pathlib import Path
import os


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    source = script_dir / "entry.png"

    output_value = os.environ.get("MAKEFUN_OUTPUT_DIR")
    output_dir = Path(output_value) if output_value else Path("/output")
    output_dir.mkdir(parents=True, exist_ok=True)

    destination = output_dir / "entry.png"
    payload = source.read_bytes()
    destination.write_bytes(payload)

    print(f"Copied entry.png to {destination} ({len(payload)} bytes)")


if __name__ == "__main__":
    main()
