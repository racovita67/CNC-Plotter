import customtkinter
import os
from PIL import Image
import tkinter
from tkinter import filedialog
from threading import Thread
from time import sleep
import GerberReader

customtkinter.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
customtkinter.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"
image_path = os.path.join(os.path.dirname(os.path.realpath(__file__)), "gui_images")
gcode_path = "g_code.txt"  # Init gcode file path


def write_file_into_textbox(filename, textbox):
    # Read from file and save into TextBox.
    if filename:  # Check if filename is not ''.
        file = open(filename, 'r', encoding='utf-8')
        file_line = file.readline()
        textbox.configure(state='normal')  # Disable read-only mode
        textbox.delete(1.0, tkinter.END)
        while file_line != '':
            textbox.insert(tkinter.INSERT, file_line)
            file_line = file.readline()
        textbox.configure(state='disabled')  # Enable read-only mode


class DynamicRadioButtonMenuFrame(customtkinter.CTkFrame):
    def __init__(self, master, values: list):
        super().__init__(master)
        self.values = values
        self.rb_frames = []
        self.rfdict = {}
        self.radio_var = tkinter.IntVar(value=0)
        self.r_val = 0

        self.configure(fg_color='transparent')
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(self.r_val, weight=1)

        for i, value in enumerate(self.values):
            rb_frame = customtkinter.CTkFrame(self, fg_color='grey40')
            rb_frame.grid(row=i, column=0, pady=(0, 7), sticky="news")
            self.rb_frames.append(rb_frame)

            radio_button = customtkinter.CTkRadioButton(rb_frame, text=value, variable=self.radio_var, value=i,
                                                        font=('Helvetica', 14, "bold"))
            radio_button.grid(row=0, column=0, padx=10, pady=2, sticky="news")
            self.rfdict[rb_frame] = list()
            self.rfdict[rb_frame].append(radio_button)

        Thread(target=self.resize, daemon=True).start()

    def register_widgets(self):  # Take the reference of widgets within every frame grid system.
        frame = self.rb_frames[self.r_val]
        n_rw = len(self.rfdict[frame])  # The number of registered widgets
        n_cw = frame.size()[1]  # Number of widgets within the grid system of the frames (only 1 column)
        if n_rw < n_cw:
            for widget in frame.grid_slaves():
                if widget not in self.rfdict[frame]:
                    self.rfdict[frame].append(widget)

    def resize(self):
        """
        Must be used within a Thread to change the GUI in real time.
        """
        self.r_val = len(self.rb_frames)-1
        while True:
            sleep(0.1)  # More time allocated for main thread than this thread.
            new_r_val = self.radio_var.get()
            if self.r_val != new_r_val:  # If radio value changed
                self.register_widgets()
                self.grid_rowconfigure(self.r_val, weight=0)  # Old value
                old_frame = self.rb_frames[self.r_val]
                for widget in old_frame.grid_slaves():  # Reference the widgets within frame's grid system.
                    rows = len(old_frame.grid_slaves())
                    if rows > 1:  # If there is more than 1 widget remaining
                        widget.grid_forget()

                self.grid_rowconfigure(new_r_val, weight=1)  # New value
                for i, widget in enumerate(self.rfdict[self.rb_frames[new_r_val]]):
                    if i > 0:
                        widget.grid(row=i, column=0, padx=5, pady=(0, 5), sticky="news")
                self.r_val = new_r_val  # Assign the new radio value to r_val


class LeftMainFrame(customtkinter.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Data Frame -> Coordinates
        self.data_frame = customtkinter.CTkFrame(master=self)
        self.data_frame.grid_columnconfigure(0, weight=1)
        self.data_frame.grid(row=0, column=0, padx=5, pady=5, sticky="news")

        self.label_title = customtkinter.CTkLabel(master=self.data_frame, text="Coordinates", fg_color="transparent",
                                                  font=("Helvetica", 20, 'bold'))
        self.label_title.grid(row=0, column=0, columnspan=3, padx=10, pady=(0, 0), sticky="new")

        self.info_frame_x = self.InfoFrame(self.data_frame, "Unit", corner_radius=0, fg_color="transparent")
        self.info_frame_x.grid(row=1, column=0, columnspan=3, padx=10, pady=(0, 0), sticky="ew")

        self.axis_label = customtkinter.CTkLabel(master=self.data_frame, text="Axis", font=("Helvetica", 10, 'bold'),
                                                 height=1)
        self.axis_label.grid(row=2, column=0, padx=(18, 0), sticky="nw")
        self.currentpos_label = customtkinter.CTkLabel(master=self.data_frame, text="Current", font=("Helvetica", 10, 'bold'),
                                                       height=1)
        self.currentpos_label.grid(row=2, column=1, padx=(0, 47), sticky="nw")
        self.targetpos_label = customtkinter.CTkLabel(master=self.data_frame, text="Target", font=("Helvetica", 10, 'bold'),
                                                      height=1)
        self.targetpos_label.grid(row=2, column=2, padx=(0, 35), sticky="nw")

        self.coordinate_frame_x = self.CoordinateFrame(self.data_frame, "X", corner_radius=0, fg_color="transparent")
        self.coordinate_frame_x.grid(row=3, column=0, columnspan=3, padx=10, pady=(0, 0), sticky="ew")

        self.coordinate_frame_y = self.CoordinateFrame(self.data_frame, "Y", corner_radius=0, fg_color="transparent")
        self.coordinate_frame_y.grid(row=4, column=0, columnspan=3, padx=10, pady=(5, 0), sticky="ew")

        self.coordinate_frame_z = self.CoordinateFrame(self.data_frame, "Z", corner_radius=0, fg_color="transparent")
        self.coordinate_frame_z.grid(row=5, column=0, columnspan=3, padx=10, pady=5, sticky="ew")
        # End of Data Frame -> Coordinates

        self.gerberloader_frame = self.GerberLoaderFrame(self)
        self.gerberloader_frame.grid(row=1, column=0, padx=5, pady=5, sticky="news")

    class GerberLoaderFrame(customtkinter.CTkFrame):
        def __init__(self, master):
            super().__init__(master)
            self.upload_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "upload_white.png")),
                                                       size=(30, 30))
            self.square_dim = 150
            self.grid_columnconfigure(0, weight=1)
            self.grid_rowconfigure(1, weight=1)

            self.label_title = customtkinter.CTkLabel(master=self, text="Gerber/GCode",
                                                      fg_color="transparent",
                                                      font=("Helvetica", 20, 'bold'))
            self.label_title.grid(row=0, column=0, padx=10, sticky="new")

            self.radio_var_frame = DynamicRadioButtonMenuFrame(self, ["Gerber", "G Code"])
            self.radio_var_frame.grid(row=1, column=0, padx=10, sticky="news")
            self.radio_var_frame.rb_frames[0].grid_rowconfigure(1, weight=1)
            self.radio_var_frame.rb_frames[1].grid_rowconfigure(1, weight=1)

            self.scframe = self.ScrollableTextBoxFrame(self.radio_var_frame.rb_frames[0])
            self.scframe.grid(row=1, column=0, padx=5, pady=(0, 5), sticky="news")

            self.scframe2 = self.ScrollableTextBoxFrame(self.radio_var_frame.rb_frames[1])
            self.scframe2.grid(row=1, column=0, padx=5, pady=(0, 5), sticky="news")

            self.loadgerber_button = customtkinter.CTkButton(master=self,
                                                             width=int(self.square_dim / 2), height=int(self.square_dim / 2),
                                                             image=self.upload_image, compound="top",
                                                             text="Load Gerber\n", fg_color='grey8',
                                                             font=("Helvetica", 11, 'bold'), border_width=1,
                                                             border_color="grey85")
            self.loadgerber_button.grid(row=2, column=0, padx=10, pady=(0, 5))


        class ScrollableTextBoxFrame(customtkinter.CTkFrame):
            def __init__(self, master):
                super().__init__(master)

                # self.configure(corner_radius=0)
                self.grid_rowconfigure(0, weight=1)
                self.grid_columnconfigure(0, weight=1)

                self.textbox = customtkinter.CTkTextbox(master=self, fg_color="transparent", width=160,
                                                        activate_scrollbars=False, wrap=tkinter.NONE, state="disabled")
                self.textbox.grid(row=0, column=0, padx=(2, 0), pady=(2, 0), sticky="nws")

                # create X CTk scrollbar
                self.ctk_textbox_xscrollbar = customtkinter.CTkScrollbar(master=self, width=160,
                                                                         command=self.textbox.xview,
                                                                         orientation=tkinter.HORIZONTAL,
                                                                         height=12)
                self.ctk_textbox_xscrollbar.grid(row=1, column=0, padx=(2, 0), pady=(0, 2), sticky="news")

                # connect textbox scroll event to CTk scrollbar
                self.textbox.configure(xscrollcommand=self.ctk_textbox_xscrollbar.set)

                # create Y CTk scrollbar
                self.ctk_textbox_yscrollbar = customtkinter.CTkScrollbar(master=self,
                                                                         command=self.textbox.yview,
                                                                         orientation=tkinter.VERTICAL,
                                                                         width=12)
                self.ctk_textbox_yscrollbar.grid(row=0, column=1, padx=(0, 2), pady=(2,0), sticky="news")
                # connect textbox scroll event to CTk scrollbar
                self.textbox.configure(yscrollcommand=self.ctk_textbox_yscrollbar.set)

    class InfoFrame(customtkinter.CTkFrame):
        """
        Used within LeftMainFrame
        """
        def __init__(self, master, coordinate: str, **kwargs):
            super().__init__(master, **kwargs)
            self.grid_columnconfigure(1, weight=1)
            self.grid_rowconfigure(0, weight=1)

            self.title_label = customtkinter.CTkLabel(master=self,
                                                      text=coordinate, fg_color="sea green", corner_radius=5,
                                                      font=("Helvetica", 20, 'bold'), height=35)
            self.title_label.configure(width=self.title_label.cget("height"))
            self.title_label.grid(row=0, column=0, sticky="nsew")

            self.frame_shadow = customtkinter.CTkFrame(master=self, fg_color="grey50", corner_radius=0, border_width=1,
                                                       border_color="grey45")
            self.frame_shadow.grid_columnconfigure(0, weight=1)
            self.frame_shadow.grid(row=0, column=1, pady=(2, 0), sticky="new")

            self.frame_numbers = customtkinter.CTkFrame(master=self.frame_shadow, border_width=1, border_color="grey85",
                                                        corner_radius=0, fg_color="grey5")
            self.frame_numbers.grid_columnconfigure(0, weight=1)
            self.frame_numbers.grid(row=0, column=0, padx=0, pady=(0, 2), sticky="new")

            self.label_info = customtkinter.CTkLabel(master=self.frame_numbers, text="mm",
                                                     font=("Helvetica", 18, 'bold'),
                                                     height=self.title_label.cget("height") - 8)
            self.label_info.grid(row=0, column=0, pady=1, padx=(0, 1), sticky="nsew")

    class CoordinateFrame(customtkinter.CTkFrame):
        """
        Used within LeftMainFrame
        """
        def __init__(self, master, coordinate: str, **kwargs):
            super().__init__(master, **kwargs)
            self.grid_columnconfigure(1, weight=1)
            self.grid_rowconfigure(0, weight=1)

            self.title_label = customtkinter.CTkLabel(master=self,
                                                      text=coordinate, fg_color="sea green", corner_radius=5,
                                                      font=("Helvetica", 20, 'bold'), height=35)
            self.title_label.configure(width=self.title_label.cget("height"))
            self.title_label.grid(row=0, column=0, sticky="nsew")

            self.frame_shadow = customtkinter.CTkFrame(master=self, fg_color="grey50", corner_radius=0, border_width=1,
                                                       border_color="grey45")
            self.frame_shadow.grid_columnconfigure(0, weight=1)
            self.frame_shadow.grid(row=0, column=1, pady=(2, 0), sticky="new")

            self.frame_numbers = customtkinter.CTkFrame(master=self.frame_shadow, border_width=1, border_color="grey85",
                                                        corner_radius=0, fg_color="grey5")
            self.frame_numbers.grid_columnconfigure((0, 1), weight=1)
            self.frame_numbers.grid(row=0, column=0, padx=0, pady=(0, 2), sticky="new")

            self.label_currentpos = customtkinter.CTkLabel(master=self.frame_numbers, text="0.000",
                                                           font=("Helvetica", 15, 'bold'),
                                                           height=self.title_label.cget("height") - 8, width=75)
            self.label_currentpos.grid(row=0, column=0, pady=1, sticky="nsew")

            self.label_targetpos = customtkinter.CTkLabel(master=self.frame_numbers, text="0.000",
                                                          font=("Helvetica", 15, 'bold'),
                                                          height=self.title_label.cget("height") - 8, width=75)
            self.label_targetpos.grid(row=0, column=1, padx=(0, 2), pady=1, sticky="nsew")

        def x_update_pos(self, old_val, new_val):
                if new_val[0:3] == "G00" or new_val[0:3] == "G01":
                    xval = new_val[new_val.find("X") + 1: new_val.find("Y") - 1]
                    self.label_currentpos.configure(text = self.label_targetpos.cget('text'))
                    self.label_targetpos.configure(text=xval)

        def y_update_pos(self, old_val, new_val):
            if new_val[0:3] == "G00" or new_val[0:3] == "G01":
                yval = new_val[new_val.find("Y") + 1: new_val.find(";")]
                self.label_currentpos.configure(text=self.label_targetpos.cget('text'))
                self.label_targetpos.configure(text=yval)

        def z_update_pos(self, old_val, new_val):
            if new_val[0:3] == "G00":
                zval = "0.000"
                self.label_currentpos.configure(text = self.label_targetpos.cget('text'))
                self.label_targetpos.configure(text=zval)
            elif new_val[0:3] == "G01":
                zval = "20.000"
                self.label_currentpos.configure(text=self.label_targetpos.cget('text'))
                self.label_targetpos.configure(text=zval)


class MiddleMainFrame(customtkinter.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.label_title = customtkinter.CTkLabel(master=self,
                                                  text="Coordinate map", fg_color="transparent", corner_radius=6,
                                                  font=("Helvetica", 20, 'bold'))
        self.label_title.grid(row=0, column=0, padx=10, pady=(10, 0), sticky="news")

        self.coordinate_canvas = self.CartesianSystemCanvas(self, background='grey5', highlightthickness=0,
                                                  width=650, height=600, y_axis_divisions=11)
        self.coordinate_canvas.grid(row=1, column=0, padx=20, pady=(10, 0), sticky="nw")

        self.label_end = customtkinter.CTkLabel(master=self, text="Current command:", fg_color="gray30",
                                                corner_radius=6, font=("Helvetica", 12, "bold"))
        self.label_end.grid(row=2, column=0, padx=10, pady=(10, 20), sticky="news")

    def change_label_end(self, old_val, new_val):
        self.label_end.configure(text=f"Current command:{new_val[:-1]}")

    class CartesianSystemCanvas(customtkinter.CTkCanvas):
        def __init__(self, master, y_axis_divisions=10, **kwargs):
            super().__init__(master, **kwargs)
            self.canvas_height = int(self.cget('height'))
            self.canvas_width = int(self.cget('width'))
            self.line_ids = []
            # Create axes
            self.aboff = 0.08  # Axis Border Offset
            self.create_line(self.aboff * self.canvas_height, self.aboff * self.canvas_height,
                             self.aboff * self.canvas_height, self.canvas_height * (1 - self.aboff),
                             fill='grey90', width=2)  # Y Axis
            self.create_line(self.aboff * self.canvas_height, self.canvas_height * (1 - self.aboff),
                             self.canvas_width * (1 - self.aboff), self.canvas_height * (1 - self.aboff),
                             fill='grey90', width=2)  # X Axis
            self.create_polygon([self.aboff * self.canvas_height - 8, self.aboff * self.canvas_height,
                                 self.aboff * self.canvas_height + 8, self.aboff * self.canvas_height,
                                 self.aboff * self.canvas_height, self.aboff * self.canvas_height - 25],
                                fill='grey90')  # Y-axis arrow
            self.create_polygon([self.canvas_width * (1 - self.aboff), self.canvas_height * (1 - self.aboff) - 8,
                                 self.canvas_width * (1 - self.aboff), self.canvas_height * (1 - self.aboff) + 8,
                                 self.canvas_width * (1 - self.aboff) + 25, self.canvas_height * (1 - self.aboff)],
                                fill='grey90')  # X-axis arrow
            # Origin
            self.create_text(self.aboff * self.canvas_height - 10, self.canvas_height * (1 - self.aboff), text="0",
                             fill="white", font='Helvetica 10 bold')

            x_axis_length = self.canvas_width * (1 - self.aboff) - self.canvas_height * self.aboff
            y_axis_length = self.canvas_height * (1 - 2 * self.aboff)

            # Y-Axis scaling
            y_nr_seg = y_axis_divisions
            y_segment_len = 10
            self.y_segment_gap = y_axis_length / y_nr_seg
            for segment in range(1, y_nr_seg):
                y_segment = self.aboff * self.canvas_height + self.y_segment_gap * segment
                self.create_line(self.aboff * self.canvas_height, y_segment,
                                 self.aboff * self.canvas_height + y_segment_len, y_segment,
                                 fill='grey90', width=2)
                self.create_line(self.aboff * self.canvas_height, y_segment + self.y_segment_gap / 2,
                                 self.aboff * self.canvas_height + y_segment_len / 2,
                                 y_segment + self.y_segment_gap / 2,
                                 fill='grey90', width=2)
                self.create_text(self.aboff * self.canvas_height - 15, y_segment,
                                 text=f"{(y_nr_seg - segment) * 10}", fill="white", font=('Helvetica 10 bold'))
            # X-Axis scaling
            x_nr_seg = int(x_axis_length / (y_axis_length / y_nr_seg))
            x_segment_len = 10
            x_segment_gap = y_axis_length / y_nr_seg
            for segment in range(1, x_nr_seg):
                x_segment = self.aboff * self.canvas_height + x_segment_gap * segment
                self.create_line(x_segment, self.canvas_height * (1 - self.aboff),
                                 x_segment, self.canvas_height * (1 - self.aboff) - x_segment_len,
                                 fill='grey90', width=2)
                self.create_line(x_segment - x_segment_gap / 2, self.canvas_height * (1 - self.aboff),
                                 x_segment - x_segment_gap / 2,
                                 self.canvas_height * (1 - self.aboff) - x_segment_len / 2,
                                 fill='grey90', width=2)
                self.create_text(x_segment, self.canvas_height * (1 - self.aboff) + 15,
                                 text=f"{segment * 10}", fill="white", font=('Helvetica 10 bold'))

            # Grid along X-Axis
            for segment in range(1, y_nr_seg):
                y_segment = self.aboff * self.canvas_height + self.y_segment_gap * segment
                self.create_line(self.aboff * self.canvas_height + y_segment_len + 2, y_segment,
                                 self.aboff * self.canvas_height + x_segment_gap * x_nr_seg - 1, y_segment,
                                 fill='grey15', width=2, dash=(10, 1))
            # Grid along Y-axis
            for segment in range(1, x_nr_seg):
                x_segment = self.aboff * self.canvas_height + x_segment_gap * segment
                self.create_line(x_segment, self.canvas_height * (1 - self.aboff) - 10,
                                 x_segment, self.canvas_height * (1 - self.aboff) - self.y_segment_gap * y_nr_seg,
                                 fill='grey15', width=2, dash=(10, 1))

            """
                Make a function to draw lines in our cartesian coordinate system. We need a basis transformation.
                (0, 0) -> (aboff*self.canvas_height, self.canvas_height*(1-aboff))
                new_unit = y_segment_gap/10
                (x, y) -> (aboff*self.canvas_height + new_unit * x, self.canvas_height*(1-aboff) - new_unit * y)
            """

        def cartesiansys_create_line(self, x1, y1, x2, y2, fill='grey90', width=2):
            new_unit = self.y_segment_gap / 10
            line_id = self.create_line(self.aboff * self.canvas_height + new_unit * x1,
                                       self.canvas_height * (1 - self.aboff) - new_unit * y1,
                                       self.aboff * self.canvas_height + new_unit * x2,
                                       self.canvas_height * (1 - self.aboff) - new_unit * y2,
                                       fill=fill, width=width)
            self.line_ids.append(line_id)

        def cartesiansys_create_oval(self, x1, y1, x2, y2, outline='grey90', width=2):
            new_unit = self.y_segment_gap / 10
            line_id = self.create_oval(self.aboff * self.canvas_height + new_unit * x1,
                                       self.canvas_height * (1 - self.aboff) - new_unit * y1,
                                       self.aboff * self.canvas_height + new_unit * x2,
                                       self.canvas_height * (1 - self.aboff) - new_unit * y2,
                                       outline=outline, width=width)
            self.line_ids.append(line_id)

        def place_origin(self, x, y, color='red', width=2):
            size = 1.3
            self.cartesiansys_create_line(x-size, y+size, x+size, y-size, color, width)
            self.cartesiansys_create_line(x-size, y-size, x+size, y+size, color, width)
            self.cartesiansys_create_oval(x-size, y+size, x+size, y-size, color, width)


class RightMainFrame(customtkinter.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.constatus_frame = self.ConnectionStatusFrame(self, "MCU Connection")
        self.constatus_frame.grid(row=0, column=0, padx=5, pady=5, sticky="news")

        self.autocmd_frame = self.AutomaticCommandsFrame(self)
        self.autocmd_frame.grid(row=1, column=0, padx=5, pady=5, sticky="news")

        self.mancmd_frame = self.ManualCommandsFrame(self)
        self.mancmd_frame.grid(row=2, column=0, padx=5, pady=5, sticky="news")

    class AutomaticCommandsFrame(customtkinter.CTkFrame):
        def __init__(self, master):
            super().__init__(master)
            self.run_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "run_white.png")),
                                                       size=(30, 30))
            self.pause_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "pause_white.png")),
                                                       size=(30, 30))
            self.grid_columnconfigure(0, weight=1)
            self.grid_columnconfigure(1, weight=1)
            self.label_title = customtkinter.CTkLabel(master=self, text="Automatic Commands", fg_color="transparent",
                                                      corner_radius=6, font=("Helvetica", 20, 'bold'))
            self.label_title.grid(row=0, column=0, columnspan=2, padx=10, pady=(5, 0), sticky="new")

            self.run_button = customtkinter.CTkButton(master=self,
                                                             width=70, height=60,
                                                             image=self.run_image, compound="top",
                                                             text="Run\n", fg_color='grey8',
                                                             font=("Helvetica", 11, 'bold'), border_width=1,
                                                             border_color="grey85")
            self.run_button.grid(row=1, column=0, padx=(15, 0), pady=(3, 7))

            self.pause_button = customtkinter.CTkButton(master=self,
                                                             width=70, height=60,
                                                             image=self.pause_image, compound="top",
                                                             text="Pause\n", fg_color='grey8',
                                                             font=("Helvetica", 11, 'bold'), border_width=1,
                                                             border_color="grey85")
            self.pause_button.grid(row=1, column=1, padx=(0, 15), pady=(3, 7))

    class ManualCommandsFrame(customtkinter.CTkFrame):
        def __init__(self, master):
            super().__init__(master)
            self.dict_moveval={0: 0.1,
                               0.25: 0.5,
                               0.5: 1,
                               0.75: 5,
                               1: 10}
            self.grid_columnconfigure(0, weight=1)

            self.label_title = customtkinter.CTkLabel(master=self, text="Manual Commands", fg_color="transparent",
                                                      corner_radius=6, font=("Helvetica", 20, 'bold'), width=250)
            self.label_title.grid(row=0, column=0, padx=10, pady=(5, 0), sticky="new")

            self.vb1_frame = self.ButtomVectorFrame(self)
            self.vb1_frame.grid(row=1, column=0, padx=10, pady=3, sticky="new")

            self.len_frame = customtkinter.CTkFrame(self)
            self.len_frame.grid_columnconfigure(0, weight=1)
            self.len_frame.grid_columnconfigure(1, weight=1)
            self.len_frame.grid_columnconfigure(2, weight=1)
            self.len_frame.grid_columnconfigure(3, weight=1)
            self.len_frame.grid_columnconfigure(4, weight=1)
            self.len_frame.grid(row=2, column=0, padx=10, pady=5, sticky="new")

            self.label1 = customtkinter.CTkLabel(master=self.len_frame, text="Travel Distance",
                                                 font=("Helvetica", 20, 'bold'), height=1)
            self.label1.grid(row=0, column=0, columnspan=5, pady=5, sticky="n")

            self.label1 = customtkinter.CTkLabel(master=self.len_frame, text="0.1", font=("Helvetica", 10, 'bold'),
                                                 height=1)
            self.label1.grid(row=1, column=0, sticky="n")

            self.label2 = customtkinter.CTkLabel(master=self.len_frame, text="0.5", font=("Helvetica", 10, 'bold'),
                                                 height=1)
            self.label2.grid(row=1, column=1, sticky="n")

            self.label3 = customtkinter.CTkLabel(master=self.len_frame, text="1", font=("Helvetica", 10, 'bold'),
                                                 height=1)
            self.label3.grid(row=1, column=2, sticky="n")

            self.label3 = customtkinter.CTkLabel(master=self.len_frame, text="5", font=("Helvetica", 10, 'bold'),
                                                 height=1)
            self.label3.grid(row=1, column=3, sticky="n")

            self.label3 = customtkinter.CTkLabel(master=self.len_frame, text="10", font=("Helvetica", 10, 'bold'),
                                                 height=1)
            self.label3.grid(row=1, column=4, sticky="n")

            self.progressbar = customtkinter.CTkProgressBar(self.len_frame)
            self.progressbar.grid(row=2, column=0, columnspan=5, padx=15, pady=3, sticky="ew")

            self.slider_1 = customtkinter.CTkSlider(self.len_frame, from_=0, to=1, number_of_steps=4)
            self.slider_1.grid(row=3, column=0, columnspan=5, padx=10, pady=3, sticky="new")
            self.slider_1.configure(command=self.progressbar.set)

        def get_move_value(self):
            return self.slider_1.get()

        class ButtomVectorFrame(customtkinter.CTkFrame):
            def __init__(self, master):
                super().__init__(master)
                self.grid_columnconfigure(0, weight=1)
                self.grid_columnconfigure(1, weight=1)
                self.grid_rowconfigure(0, weight=1)
                self.up_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "up_white.png")),
                                                       size=(25, 25))
                self.left_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "left_white.png")),
                                                         size=(25, 25))
                self.right_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "right_white.png")),
                                                          size=(25, 25))
                self.down_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "down_white.png")),
                                                         size=(25, 25))
                self.zup_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "z_up.png")),
                                                        size=(25, 25))
                self.zdown_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "z_down.png")),
                                                          size=(25, 25))
                self.up_button = customtkinter.CTkButton(master=self,
                                                         width=50, height=50, font=('Calibri', 10, "bold"),
                                                         image=self.up_image, compound="top",
                                                         text="X+", fg_color='grey8', border_width=1,
                                                         border_color="grey85")
                self.up_button.grid(row=0, column=0, columnspan=2, pady=(5, 0))
                self.left_button = customtkinter.CTkButton(master=self,
                                                           width=50, height=50, font=('Calibri', 10, "bold"),
                                                           image=self.left_image, compound="top",
                                                           text="Y-", fg_color='grey8', border_width=1,
                                                           border_color="grey85")
                self.left_button.grid(row=1, column=0, padx=(15, 0))
                self.right_button = customtkinter.CTkButton(master=self,
                                                            width=55, height=55, font=('Calibri', 10, "bold"),
                                                            image=self.right_image, compound="top",
                                                            text="Y+", fg_color='grey8', border_width=1,
                                                           border_color="grey85")
                self.right_button.grid(row=1, column=1, padx=(0, 10))
                self.down_button = customtkinter.CTkButton(master=self,
                                                           width=50, height=50, font=('Calibri', 10, "bold"),
                                                           image=self.down_image, compound="top",
                                                           text="X-", fg_color='grey8', border_width=1,
                                                           border_color="grey85")
                self.down_button.grid(row=2, column=0, columnspan=2)
                self.zup_button = customtkinter.CTkButton(master=self,
                                                           width=50, height=50, font=('Calibri', 10, "bold"),
                                                           image=self.zup_image, compound="top",
                                                           text="Z+", fg_color='grey8', border_width=1,
                                                           border_color="grey85")
                self.zup_button.grid(row=3, column=0, padx=(0, 35), pady=(0, 5))
                self.zdown_button = customtkinter.CTkButton(master=self,
                                                           width=50, height=50, font=('Calibri', 10, "bold"),
                                                           image=self.zdown_image, compound="top",
                                                           text="Z-", fg_color='grey8', border_width=1,
                                                           border_color="grey85")
                self.zdown_button.grid(row=3, column=1, padx=(35, 0), pady=(0, 5))


    class ConnectionStatusFrame(customtkinter.CTkFrame):
        """
        Inner class of RightMainFrame
        """
        def __init__(self, master, title: str):
            super().__init__(master)
            self.grid_columnconfigure(1, weight=1)
            self.mcu_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "mcu.png")),
                                                    size=(45, 45))
            self.usb_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "usb.png")),
                                                    size=(45, 45))
            self.no_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "close.png")),
                                                    size=(13, 13))
            self.ck_image = customtkinter.CTkImage(Image.open(os.path.join(image_path, "checkmark.png")),
                                                    size=(13, 13))
            self.label_constatus = customtkinter.CTkLabel(master=self, text=title,
                                                          fg_color="transparent", font=("Helvetica", 20, 'bold'))
            self.label_constatus.grid(row=0, column=0, columnspan=3, padx=10, sticky="new")

            self.mcu_label = customtkinter.CTkLabel(master=self, image=self.mcu_image, text="", bg_color="transparent")
            self.mcu_label.grid(row=1, column=0, rowspan=2, padx=(3, 0), pady=(0, 5), sticky="wn")

            self.y_label = customtkinter.CTkLabel(master=self, image=self.no_image, text="", bg_color="transparent",
                                                  height=1)
            self.y_label.grid(row=1, column=1, pady=(7, 2), sticky="wse")

            # width = 0 means you let sticky handle the width.
            self.con_canvas = customtkinter.CTkCanvas(master=self, highlightthickness=0, background='grey20',  # grey20
                                                      height=35, width=135)
            self.con_canvas.grid(row=2, column=1, pady=(0, 5), sticky="sew")
            self.con_canvas.create_line(0, 2, 200, 2,
                                        fill='grey75', width=2, dash=(10, 1))

            self.usb_label = customtkinter.CTkLabel(master=self, image=self.usb_image, text="", bg_color="transparent")
            self.usb_label.grid(row=1, column=2, rowspan=2, padx=(0, 3), pady=(0, 5), sticky="en")

        def show_is_connected(self, oldval, newval):
            if newval is True:
                self.y_label.configure(image=self.ck_image)
            else:
                self.y_label.configure(image=self.no_image)



class App(customtkinter.CTk):

    WIDTH = 1100
    HEIGHT = 600

    def __init__(self):
        super().__init__()

        # configure windows
        self.title("CNC Router Interface")
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}")
        self.grid_columnconfigure((0, 2), weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.left_frame = LeftMainFrame(self)
        self.left_frame.grid(row=0, column=0, padx=(10, 5), pady=10, sticky="nsew")

        self.middle_frame = MiddleMainFrame(self)
        self.middle_frame.grid(row=0, column=1, padx=5, pady=10, sticky="nsew")

        self.right_frame = RightMainFrame(self)
        self.right_frame.grid(row=0, column=2, padx=(5, 10), pady=10, sticky="nsew")

        # Setting functions for buttons that modify widgets out of their frame
        self.left_frame.gerberloader_frame.loadgerber_button.configure(command=self.command_load_gerber)

    # Button commands that modify widgets in other parts of the program
    def command_load_gerber(self):
        """
        Load Gerber(left frame) button changes the canvas from within middle frame
        """
        filetypes = (("gerber files", "*.gbr"),)
        filename = tkinter.filedialog.askopenfilename(title="Open a file",
                                                      initialdir=os.getcwd(),
                                                      filetypes=filetypes)
        if filename:
            write_file_into_textbox(filename, self.left_frame.gerberloader_frame.scframe.textbox)
            gerber_cmd = ""
            gCE = GerberReader.GerberCommandExtractor()
            gSP = GerberReader.GerberSyntaxParser()

            gSP.create_gcode_file(gcode_path)  # Gerber Parser + G Code file
            gSP.init_gcode_file()

            gCE.open_gerber_file(filename)
            while gerber_cmd != 'EOF':
                gerber_cmd = gCE.get_command()
                if gerber_cmd != 'EOF':
                    block = gSP.syntax_parser(gerber_cmd)
                    if block:
                        gSP.write_gcode_block(block)
            gSP.close_gcode_file()  # Gerber successfully parsed into G Code.

            write_file_into_textbox(gcode_path, self.left_frame.gerberloader_frame.scframe2.textbox)

            # Draw on graph
            for id in self.middle_frame.coordinate_canvas.line_ids:
                self.middle_frame.coordinate_canvas.delete(id)
            offset_x = 60
            offset_y = 60
            self.middle_frame.coordinate_canvas.place_origin(offset_x,offset_y)
            ccx = 0 + offset_x  # Current Coord X
            ccy = 0 + offset_y  # Current Coord Y
            file = open(gcode_path, 'r', encoding='utf-8')
            block = file.readline()
            while block != '':
                if len(block) > 2:
                    if block[0:3] == "G00":
                        ccx = float(block[block.find("X") + 1: block.find("Y") - 1]) + offset_x
                        ccy = float(block[block.find("Y") + 1: block.find(";")]) + offset_y
                    if block[0:3] == "G01":
                        new_ccx = float(block[block.find("X") + 1: block.find("Y") - 1]) + offset_x
                        new_ccy = float(block[block.find("Y") + 1: block.find(";")]) + offset_y
                        self.middle_frame.coordinate_canvas.cartesiansys_create_line(ccx, ccy, new_ccx, new_ccy)
                        ccx = new_ccx
                        ccy = new_ccy
                block = file.readline()
            file.close()


