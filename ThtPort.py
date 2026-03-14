import customtkinter as ctk
import asyncio
import threading
import os
from PIL import Image, ImageTk

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class ProxyScanner(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("TurkHackTeam Port Scanner v1.0 | by Lavix")
        self.geometry("760x560")

        # Pencere ikonu
        try:
            self.iconbitmap(os.path.join("materyal", "tht.ico"))
        except:
            pass

        self.is_scanning = False

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.load_banner()

        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        self.label_title = ctk.CTkLabel(
            self.sidebar,
            text="Tarama Ayarları",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.label_title.pack(pady=20)

        self.ip_file_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Proxy Txt (Örnek: ip.txt)")
        self.ip_file_entry.pack(pady=10, padx=10)

        self.start_port = ctk.CTkEntry(self.sidebar, placeholder_text="Başlangıç Port (0)")
        self.start_port.pack(pady=10, padx=10)

        self.end_port = ctk.CTkEntry(self.sidebar, placeholder_text="Bitiş Port (65535)")
        self.end_port.pack(pady=10, padx=10)

        self.scan_button = ctk.CTkButton(
            self.sidebar,
            text="Taramayı Başlat",
            command=self.start_scan_thread
        )
        self.scan_button.pack(pady=20, padx=10)

        self.stop_button = ctk.CTkButton(
            self.sidebar,
            text="Durdur",
            fg_color="red",
            hover_color="#b22222",
            command=self.stop_scan
        )
        self.stop_button.pack(pady=5, padx=10)

        self.log_box = ctk.CTkTextbox(self, width=500)
        self.log_box.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

        self.status_label = ctk.CTkLabel(self, text="Durum: Bekleniyor...", anchor="w")
        self.status_label.grid(row=2, column=1, padx=20, pady=5, sticky="ew")

        self.log("[✓] TurkHackTeam Scanner hazır.")
        self.log("[✓] Author : Lavix")

    def load_banner(self):

        self.frames = []

        try:

            gif = Image.open(os.path.join("materyal", "tht_banner.gif"))

            while True:
                frame = ImageTk.PhotoImage(gif.copy().resize((520,120)))
                self.frames.append(frame)
                gif.seek(len(self.frames))

        except EOFError:
            pass

        except:
            return

        self.banner_label = ctk.CTkLabel(self, text="")
        self.banner_label.grid(row=0, column=0, columnspan=2, pady=10)

        self.animate(0)

    def animate(self, counter):

        if not self.frames:
            return

        frame = self.frames[counter]
        self.banner_label.configure(image=frame)

        counter += 1
        if counter >= len(self.frames):
            counter = 0

        self.after(80, lambda: self.animate(counter))

    def log(self, message):
        self.log_box.insert("end", f"{message}\n")
        self.log_box.see("end")

    def stop_scan(self):
        self.is_scanning = False
        self.log("[!] Tarama durduruluyor...")

    def start_scan_thread(self):

        if not self.is_scanning:

            self.is_scanning = True
            self.log_box.delete("0.0", "end")

            threading.Thread(
                target=self.run_async_scan,
                daemon=True
            ).start()

    def run_async_scan(self):

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        loop.run_until_complete(self.scan_logic())

    async def check_port(self, ip, port, semaphore):

        async with semaphore:

            if not self.is_scanning:
                return

            try:

                conn = asyncio.open_connection(ip, port)
                _, writer = await asyncio.wait_for(conn, timeout=1.2)

                result = f"{ip}:{port}"

                self.log(f"[+] BULUNDU -> {result}")

                with open("proxylist.txt", "a") as f:
                    f.write(result + "\n")

                writer.close()
                await writer.wait_closed()

            except:
                pass

    async def scan_logic(self):

        file_path = self.ip_file_entry.get() or "ips.txt"

        try:

            s_port = int(self.start_port.get() or 0)
            e_port = int(self.end_port.get() or 65535)

            if not os.path.exists(file_path):
                self.log(f"[!] Hata: {file_path} bulunamadı")
                self.is_scanning = False
                return

            with open(file_path, "r") as f:
                ips = [line.strip() for line in f if line.strip()]

            self.log(f"[*] {len(ips)} IP taranıyor")
            self.log(f"[*] Port aralığı : {s_port}-{e_port}")

            sem = asyncio.Semaphore(500)

            for ip in ips:

                if not self.is_scanning:
                    break

                self.status_label.configure(text=f"Durum: {ip} taranıyor...")

                tasks = [
                    self.check_port(ip, port, sem)
                    for port in range(s_port, e_port + 1)
                ]

                await asyncio.gather(*tasks)

            self.log("Tarama tamamlandı")
            self.log("Sonuçlar proxylist.txt içine kaydedildi")

            self.status_label.configure(text="Durum: Tamamlandı")

        except Exception as e:

            self.log(f"Hata: {str(e)}")

        finally:

            self.is_scanning = False


if __name__ == "__main__":

    app = ProxyScanner()
    app.mainloop()