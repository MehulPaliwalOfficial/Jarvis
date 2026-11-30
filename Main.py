from Features.Creative.Image.Engines.LocalEngine import LocalEngine


def test_local_only():
    engine = LocalEngine()

    print("Checking local availability...")
    print("AVAILABLE:", engine.available())

    if not engine.available():
        print("❌ Local engine not available")
        return

    print("⚡ Generating image using LOCAL only...")

    engine.generate(
        prompt="A futuristic robot in neon cyberpunk city, ultra detailed",
        save_path="local_test.png"
    )

    print("✅ Image generated: local_test.png")


if __name__ == "__main__":
    test_local_only()