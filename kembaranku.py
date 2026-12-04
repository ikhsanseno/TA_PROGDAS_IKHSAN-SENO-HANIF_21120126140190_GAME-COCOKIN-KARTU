"""
Game Mencocokkan Kartu Buah (Memory Match 4x4 - Emoji)

Program tugas akhir semester 1 yang menerapkan 6 modul pembelajaran:
1. Variabel, Tipe Data, dan Array
2. Pengkondisian (if / else)
3. Perulangan (for dan while)
4. OOP (Class, Object, Inheritance, Encapsulation)
5. Struktur Data Stack dan Queue (LIFO & FIFO)
6. GUI Programming (Tkinter)
"""

import random
import tkinter as tk
from tkinter import messagebox


# =====================================================================
# [MODUL 1] VARIABEL, TIPE DATA, DAN ARRAY
# =====================================================================
JUMLAH_BARIS = 4
JUMLAH_KOLOM = 4
WAKTU_TUNDA = 700        # milidetik sebelum kartu yang tidak cocok ditutup
POIN_COCOK = 10          # skor setiap menemukan 1 pasangan
KAPASITAS_STACK = 2      # maksimal 2 kartu terbuka bersamaan
KAPASITAS_QUEUE = 3      # menyimpan 3 riwayat kemenangan terakhir
JUDUL_GAME = "Game Mencocokkan Kartu Buah"
SIMBOL_TUTUP = "?"
WARNA_LATAR = "#2e4a7d"

# Array (list) berisi 8 emoji buah -> 16 kartu = 8 pasang
DAFTAR_BUAH = ["🍎", "🍌", "🍊", "🍇", "🍉", "🍓", "🍍", "🥭"]

# Dictionary warna agar setiap buah mudah dibedakan
WARNA_BUAH = {
    "🍎": "#d32f2f", "🍌": "#d4a017", "🍊": "#ef6c00", "🍇": "#7b1fa2",
    "🍉": "#2e7d32", "🍓": "#c2185b", "🍍": "#b8860b", "🥭": "#e65100",
}


# =====================================================================
# [MODUL 4] OOP - CLASS INDUK (ENCAPSULATION)
# =====================================================================
class Kartu:
    """Class induk: menyimpan data dan status sebuah kartu."""

    def __init__(self, simbol):
        # Atribut private (awalan __) -> encapsulation
        self.__simbol = simbol
        self.__terbuka = False
        self.__sudah_cocok = False

    def get_simbol(self):
        return self.__simbol

    def is_terbuka(self):
        return self.__terbuka

    def is_cocok(self):
        return self.__sudah_cocok

    def buka(self):
        self.__terbuka = True

    def tutup(self):
        self.__terbuka = False

    def tandai_cocok(self):
        self.__sudah_cocok = True
        self.__terbuka = True


# =====================================================================
# [MODUL 4] OOP - CLASS ANAK (INHERITANCE)
# =====================================================================
class KartuTombol(Kartu):
    """Class anak: mewarisi Kartu dan menambahkan tombol Tkinter."""

    def __init__(self, simbol, warna, induk, perintah_klik):
        super().__init__(simbol)  # memanggil constructor class induk
        self.__warna = warna
        self.__tombol = tk.Button(
            induk,
            text=SIMBOL_TUTUP,
            font=("Segoe UI Emoji", 28),
            width=4, height=2,
            bg="#3f5f99", fg="white",
            activebackground="#5275b5", activeforeground="white",
            relief="raised", bd=3, cursor="hand2",
            command=perintah_klik,
        )

    def get_tombol(self):
        return self.__tombol

    # Override method buka() milik class induk
    def buka(self):
        super().buka()
        self.__tombol.config(text=self.get_simbol(), bg="white", fg=self.__warna, relief="sunken")

    # Override method tutup() milik class induk
    def tutup(self):
        super().tutup()
        self.__tombol.config(text=SIMBOL_TUTUP, bg="#3f5f99", fg="white", relief="raised")

    # Override method tandai_cocok() milik class induk
    def tandai_cocok(self):
        super().tandai_cocok()
        self.__tombol.config(bg="#c8f7c5", relief="sunken", cursor="arrow")


# =====================================================================
# [MODUL 5] STRUKTUR DATA STACK (LIFO)
# =====================================================================
class Stack:
    """Stack untuk menampung kartu yang sedang dibuka (maks 2)."""

    def __init__(self, kapasitas):
        self.__data = []
        self.__kapasitas = kapasitas

    def is_empty(self):
        return len(self.__data) == 0

    def is_full(self):
        return len(self.__data) >= self.__kapasitas

    def push(self, item):
        if not self.is_full():
            self.__data.append(item)

    def pop(self):
        if not self.is_empty():
            return self.__data.pop()  # ambil data paling atas
        return None

    def size(self):
        return len(self.__data)


# =====================================================================
# [MODUL 5] STRUKTUR DATA QUEUE (FIFO)
# =====================================================================
class Queue:
    """Queue untuk menyimpan riwayat 3 kemenangan terakhir."""

    def __init__(self, kapasitas):
        self.__data = []
        self.__kapasitas = kapasitas

    def is_empty(self):
        return len(self.__data) == 0

    def is_full(self):
        return len(self.__data) >= self.__kapasitas

    def enqueue(self, item):
        if not self.is_full():
            self.__data.append(item)  # masuk dari belakang

    def dequeue(self):
        if not self.is_empty():
            return self.__data.pop(0)  # keluar dari depan
        return None

    def get_semua(self):
        return list(self.__data)


# =====================================================================
# [MODUL 6] GUI PROGRAMMING (TKINTER) & KONTROL GAME
# =====================================================================
class GameApp:
    """Class utama yang mengatur tampilan dan alur permainan."""

    def __init__(self, window):
        self.__window = window
        self.__window.title(JUDUL_GAME)
        self.__window.resizable(False, False)
        self.__window.configure(bg=WARNA_LATAR)

        # Variabel status permainan (private)
        self.__skor = 0
        self.__langkah = 0
        self.__detik = 0
        self.__pasangan = 0
        self.__papan = []                          # array 2D (4x4)
        self.__stack_terbuka = Stack(KAPASITAS_STACK)
        self.__queue_riwayat = Queue(KAPASITAS_QUEUE)
        self.__timer_aktif = False
        self.__menunggu = False
        self.__id_timer = None
        self.__id_tunda = None

        self.__buat_tampilan()
        self.__buat_kartu()

    # ---------------------- Bagian Tampilan ----------------------
    def __buat_tampilan(self):
        tk.Label(
            self.__window, text=JUDUL_GAME, font=("Arial", 18, "bold"),
            bg=WARNA_LATAR, fg="white",
        ).pack(pady=(12, 6))

        frame_info = tk.Frame(self.__window, bg=WARNA_LATAR)
        frame_info.pack(pady=4)

        self.__label_skor = tk.Label(frame_info, font=("Arial", 13, "bold"), bg=WARNA_LATAR, fg="#ffd54f")
        self.__label_langkah = tk.Label(frame_info, font=("Arial", 13, "bold"), bg=WARNA_LATAR, fg="white")
        self.__label_waktu = tk.Label(frame_info, font=("Arial", 13, "bold"), bg=WARNA_LATAR, fg="#80deea")
        self.__label_skor.grid(row=0, column=0, padx=15)
        self.__label_langkah.grid(row=0, column=1, padx=15)
        self.__label_waktu.grid(row=0, column=2, padx=15)

        self.__frame_papan = tk.Frame(self.__window, bg=WARNA_LATAR)
        self.__frame_papan.pack(padx=12, pady=8)

        tk.Button(
            self.__window, text="Main Lagi", font=("Arial", 12, "bold"),
            bg="#ffd54f", fg="#1c2b4a", width=12, cursor="hand2",
            command=self.main_lagi,
        ).pack(pady=(4, 8))

        self.__label_riwayat = tk.Label(self.__window, font=("Arial", 10), bg=WARNA_LATAR, fg="#cfd8dc")
        self.__label_riwayat.pack(pady=(0, 12))

        self.__update_info()

    def __buat_kartu(self):
        daftar_kartu = DAFTAR_BUAH * 2   # setiap buah dibuat 2 kali (berpasangan)
        random.shuffle(daftar_kartu)     # acak posisi kartu

        self.__papan = []
        indeks = 0
        # [MODUL 3] Perulangan bersarang untuk membuat grid 4x4
        for baris in range(JUMLAH_BARIS):
            satu_baris = []
            for kolom in range(JUMLAH_KOLOM):
                simbol = daftar_kartu[indeks]
                indeks += 1
                kartu = KartuTombol(
                    simbol,
                    WARNA_BUAH[simbol],
                    self.__frame_papan,
                    lambda b=baris, k=kolom: self.klik_kartu(b, k),
                )
                kartu.get_tombol().grid(row=baris, column=kolom, padx=4, pady=4)
                satu_baris.append(kartu)
            self.__papan.append(satu_baris)

    def __update_info(self):
        self.__label_skor.config(text=f"Skor: {self.__skor}")
        self.__label_langkah.config(text=f"Langkah: {self.__langkah}")
        self.__label_waktu.config(text=f"Waktu: {self.__format_waktu()}")

        if self.__queue_riwayat.is_empty():
            riwayat = "Belum ada"
        else:
            riwayat = " -> ".join(self.__queue_riwayat.get_semua())
        self.__label_riwayat.config(text=f"Riwayat Menang (Queue): {riwayat}")

    # ---------------------- Bagian Logika Game ----------------------
    def klik_kartu(self, baris, kolom):
        kartu = self.__papan[baris][kolom]

        # [MODUL 2] Pengkondisian: abaikan klik yang tidak valid
        if self.__menunggu or kartu.is_terbuka() or kartu.is_cocok():
            return

        if not self.__timer_aktif:
            self.__mulai_timer()

        kartu.buka()
        self.__stack_terbuka.push(kartu)   # masukkan kartu ke Stack

        if self.__stack_terbuka.is_full():  # sudah 2 kartu terbuka
            self.__langkah += 1
            self.__update_info()
            self.__cek_cocok()

    def __cek_cocok(self):
        # Ambil 2 kartu dari Stack (LIFO: yang terakhir masuk keluar duluan)
        kartu_dua = self.__stack_terbuka.pop()
        kartu_satu = self.__stack_terbuka.pop()

        # [MODUL 2] Pengkondisian: cek apakah kedua simbol sama
        if kartu_satu.get_simbol() == kartu_dua.get_simbol():
            kartu_satu.tandai_cocok()
            kartu_dua.tandai_cocok()
            self.__skor += POIN_COCOK
            self.__pasangan += 1
            self.__update_info()
            self.__cek_menang()
        else:
            self.__menunggu = True
            self.__id_tunda = self.__window.after(
                WAKTU_TUNDA, lambda: self.__tutup_kartu(kartu_satu, kartu_dua)
            )

    def __tutup_kartu(self, kartu_satu, kartu_dua):
        kartu_satu.tutup()
        kartu_dua.tutup()
        self.__menunggu = False
        self.__id_tunda = None

    def __cek_menang(self):
        # [MODUL 2] Pengkondisian: menang jika semua pasangan ditemukan
        if self.__pasangan == len(DAFTAR_BUAH):
            self.__hentikan_timer()
            catatan = f"{self.__format_waktu()} ({self.__langkah} lkh)"

            # Queue (FIFO): jika penuh, hapus riwayat paling lama dulu
            if self.__queue_riwayat.is_full():
                self.__queue_riwayat.dequeue()
            self.__queue_riwayat.enqueue(catatan)
            self.__update_info()

            messagebox.showinfo(
                "Selamat!",
                "Semua pasangan kartu berhasil ditemukan!\n\n"
                f"Waktu   : {self.__format_waktu()}\n"
                f"Langkah : {self.__langkah}\n"
                f"Skor    : {self.__skor}",
            )

    # ---------------------- Bagian Timer ----------------------
    def __mulai_timer(self):
        self.__timer_aktif = True
        self.__id_timer = self.__window.after(1000, self.__jalankan_timer)

    def __jalankan_timer(self):
        if self.__timer_aktif:
            self.__detik += 1
            self.__update_info()
            self.__id_timer = self.__window.after(1000, self.__jalankan_timer)

    def __hentikan_timer(self):
        self.__timer_aktif = False
        if self.__id_timer is not None:
            self.__window.after_cancel(self.__id_timer)
            self.__id_timer = None

    def __format_waktu(self):
        return f"{self.__detik // 60:02d}:{self.__detik % 60:02d}"

    # ---------------------- Bagian Reset ----------------------
    def main_lagi(self):
        self.__hentikan_timer()
        if self.__id_tunda is not None:
            self.__window.after_cancel(self.__id_tunda)
            self.__id_tunda = None

        # [MODUL 3] Perulangan for: hapus semua tombol kartu lama
        for satu_baris in self.__papan:
            for kartu in satu_baris:
                kartu.get_tombol().destroy()

        # [MODUL 3] Perulangan while: kosongkan Stack
        while not self.__stack_terbuka.is_empty():
            self.__stack_terbuka.pop()

        self.__skor = 0
        self.__langkah = 0
        self.__detik = 0
        self.__pasangan = 0
        self.__menunggu = False

        self.__buat_kartu()
        self.__update_info()


# =====================================================================
# PROGRAM UTAMA
# =====================================================================
if __name__ == "__main__":
    jendela = tk.Tk()
    aplikasi = GameApp(jendela)
    jendela.mainloop()