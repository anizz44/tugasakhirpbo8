"""Entry point utama aplikasi CLI Mini SIAKAD."""

from siakad import SIAKAD


def main() -> None:
    sistem = SIAKAD()
    sistem.jalankan()


if __name__ == "__main__":
    main()
