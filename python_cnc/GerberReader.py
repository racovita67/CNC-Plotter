import re


# Function to replace multiple occurrences
# of a character by a single character
def replace(string, char):
    pattern = char + '{2,}'
    string = re.sub(pattern, char, string)
    return str(string)


class GerberCommandExtractor:
    """
    Class enables you to extract commands one by one from a gerber file type.
    """
    def __init__(self):
        self.buffer = ""
        self.buffer_size = 50
        self.cmd = ""
        self.cmd_idx = 0
        self.cmd_list = []
        self.is_command = False
        self.file = None

    def open_gerber_file(self, path):
        self.file = open(path, 'r', encoding='utf-8')

    def _read_from_file(self):
        self.buffer = self.file.read(self.buffer_size)

    def get_command(self):
        """
        Vars: cmd_list contine mai multe comenzi separate de '\n' In general ultima comanda
              Nu se va termina cu "*" sau "%", deci va fi incompleta.
        Flows: Fie cmd_list[cmd_idx] contine toata comanda, caz in care se copiaza direct in cmd,
               (is_command == True)
               fie cmd_list[cmd_idx] contine doar o parte din toata comanda, caz in care
               restul comenzii se va regasii, dupa citire din fisier, in cmd_list[0].
               (is_command == False)
        replace takes care of multiple '\n' occurences found within the string
        """
        self.cmd = ""

        while self.is_command is False:
            if self.cmd_idx == len(self.cmd_list):
                self._read_from_file()
                self.buffer = replace(self.buffer, '\n')
                self.cmd_list = self.buffer.strip('\n').split("\n")
                self.cmd_idx = 0

            if self.cmd_list[self.cmd_idx] == '':  # Check for end of file.
                self.close_gerber_file()
                return 'EOF'

            self.cmd = self.cmd + self.cmd_list[self.cmd_idx]
            self.cmd_idx += 1
            if self.cmd[0] == '%' and len(self.cmd) > 1:
                if self.cmd[len(self.cmd)-1] == '%':
                    self.is_command = True
            elif self.cmd[len(self.cmd)-1] == '*':
                self.is_command = True
            else:
                self.is_command = False

        self.is_command = False  # Prepare for next command.
        return self.cmd

    def close_gerber_file(self):
        self.file.close()


class GerberSyntaxParser:
    """
    Dependencies: re
    Class implements string pattern recognition using regular expressions.
    Usually 'p' stands for pattern and 'r' for raw
    """
    def __init__(self):
        self.current_point = [0, 0]

        # general regular expressions used to create more complex regex.
        r_uint = r'[0-9]+'
        r_int = r'[+-]?[0-9]+'
        r_field = r'[^%*,]+'
        self.r_AtributeName = r_field
        self.r_AtributeValue = fr'(,{r_field})'

        # regular expressions
        self.p_cmd = re.compile(r"(([^%*]+)\*$)|(^%([^%*]+)(\*%)$)")
        self.p_coordinate_cmd = re.compile(r"^%(FS|MO)")
        self.p_mode = re.compile(r"^%(MO(MM|IN))(\*%)$")
        self.p_FS = re.compile(r'^%(FSLAX)[1-6][56]Y[1-6][56](\*%)$')
        self.p_comment = re.compile(r"^G04")
        self.p_AD = re.compile(r'^%(AD)|(ADD)[1-9][0-9]*[._$a-zA-Z][._$a-zA-Z0-9]{0,126}'
                               r',[+-]?((([0-9]+)(\.[0-9]*)?)|(\.[0-9]+))')  # Incomplete
        self.p_TSC = re.compile(r'^%(LP)|(LM)|(LR)|(LS)')
        self.p_LP = re.compile(r'^%(LP([CD]))(\*%)$')
        self.p_Dnn = re.compile(r'D' + r_uint)
        self.p_operation = re.compile(r'((D01|D02|D03)\*)$')
        self.p_D01_linear = re.compile(r'X' + r_int + r'Y' + r_int + r'D01\*$')
        self.p_D02 = re.compile(r'X' + r_int + r'Y' + r_int + r'D02\*$')
        self.p_D03 = re.compile(r'X' + r_int + r'Y' + r_int + r'D03\*$')
        self.p_isc = re.compile(r'(G01)|(G02)|(G03)|(G75)')
        self.p_G01 = re.compile(r'G01/*')
        self.p_G02 = re.compile(r'G02/*')
        self.p_G03 = re.compile(r'G03/*')
        self.p_G75 = re.compile(r'G75/*')
        self.p_attribute = re.compile(r'^%((TF)|(TA)|(TO)|(TD))')
        self.p_TF = re.compile(fr'^%TF{self.r_AtributeName}{self.r_AtributeValue}*')
        self.p_TA = re.compile(fr'^%TA{self.r_AtributeName}{self.r_AtributeValue}*')
        self.p_TO = re.compile(fr'^%TO{self.r_AtributeName}{self.r_AtributeValue}*')
        self.p_TD = re.compile(fr'^%TD{self.r_AtributeName}')
        self.p_M02 = re.compile(r'M02/*')

        # Status variables.
        self.atrfile_dict = {}
        self.x_intdig = 0  # Integer digits on X axis
        self.x_decdig = 0  # Decimal digits on Y axis
        self.y_intdig = 0
        self.y_decdig = 0

        # G Code File
        self.f_gc = None

    # Gcode Methods
    def create_gcode_file(self, path):
        self.f_gc = open(path, "w")

    def write_gcode_block(self, block: str):
        c = block.count("\n")
        if c == 0:  # Good enough verification of a GCode block
            self.f_gc.write(block + "\n")
        elif c == 1:
            if block[-1] == '\n':
                self.f_gc.write(block)

    def init_gcode_file(self):
        """
        Initialization of the G Code File
        G0 - Move as fast as possible                   G90 - Absolute programming
        G54 - Set fixture offset / adica originea       G17 - XY Plane Selection
        """
        self.write_gcode_block("O0001;")  # Sets the program ID.
        self.write_gcode_block("G54 G90 G94 G17;")


    def close_gcode_file(self):
        if self.f_gc:
            self.f_gc.close()

    # Parser Methods
    def _is_command(self, gcmd: str):
        return self.p_cmd.match(gcmd)

    def _is_coordinate_command(self, gcmd: str):
        return self.p_coordinate_cmd.match(gcmd)

    def _is_mode(self, gcmd: str):
        return self.p_mode.match(gcmd)

    def _is_format_specifier(self, gcmd: str):
        return self.p_FS.match(gcmd)

    def _is_comment(self, gcmd: str):
        return self.p_comment.match(gcmd)

    def _is_aperture_definition(self, gcmd: str):
        return self.p_AD.match(gcmd)

    def _is_transformation_state_command(self, gcmd: str):
        return self.p_LP.match(gcmd)

    def _is_load_polarity(self, gcmd: str):
        return self.p_LP.match(gcmd)

    def _is_set_current_apperture(self, gcmd):
        return self.p_Dnn.match(gcmd)

    def _is_operation(self, gcmd):
        return self.p_operation.search(gcmd)

    def _is_interpolation_linear(self, gcmd):
        return self.p_D01_linear.match(gcmd)

    def _is_move(self, gcmd):
        return self.p_D02.match(gcmd)

    def _is_flash(self, gcmd):
        return self.p_D03.match(gcmd)

    def _is_interpolation_state_command(self, gcmd):
        return self.p_isc.match(gcmd)

    def _is_linear_interpolation_g01(self, gcmd):
        return self.p_G01.match(gcmd)

    def _is_circular_interpolation_g02(self, gcmd):
        return self.p_G02.match(gcmd)

    def _is_circular_interpolation_g03(self, gcmd):
        return self.p_G03.match(gcmd)

    def _is_circular_interpolation_g75(self, gcmd):
        return self.p_G75.match(gcmd)

    def _is_atribute(self, gcmd):
        return self.p_attribute.match(gcmd)

    def _is_file_atribute(self, gcmd):
        return self.p_TF.match(gcmd)

    def _is_aperture_atribute(self, gcmd):
        return self.p_TA.match(gcmd)

    def _is_object_atribute(self, gcmd):
        return self.p_TO.match(gcmd)

    def _is_delete_atribute(self, gcmd):
        return self.p_TD.match(gcmd)

    def _is_EOF(self, gcmd):
        return self.p_M02.match(gcmd)

    # Return the equivalent of the G Code Command.
    def syntax_parser(self, gcmd: str):
        if self._is_command(gcmd):
            pass  # print(end='\t')
            if self._is_comment(gcmd):
                pass  # print("Linie de comentariu")
            elif self._is_coordinate_command(gcmd):
                if self._is_format_specifier(gcmd):  # -- Number of integers and decimal digits -- #
                    self.x_intdig = int(gcmd[6])
                    self.x_decdig = int(gcmd[7])
                    self.y_intdig = int(gcmd[9])
                    self.y_decdig = int(gcmd[10])
                elif self._is_mode(gcmd):
                    mode = gcmd[3:5]
                    if mode == "MM":
                        pass  # print("Coordonatele sunt in milimetrii.")
                    elif mode == "IN":
                        pass  # print("Coordonatele sunt in inch")
            elif self._is_atribute(gcmd):
                if self._is_file_atribute(gcmd):  # Store attributes into local dictionary.
                    m1 = re.search(self.r_AtributeName, gcmd)
                    m2 = re.findall(self.r_AtributeValue, gcmd)
                    atrname = m1.group()[3:]
                    list_atrval = m2
                    self.atrfile_dict[atrname] = [s.strip(",") for s in list_atrval]
                    pass  # print("File atribute. Doc says nothing happens if ignored. Pg.17")
                elif self._is_aperture_atribute(gcmd):
                    pass  # print("Aperture atribute. Doc says nothing happens if ignored. Pg.17")
                elif self._is_object_atribute(gcmd):
                    pass  # print("Object atribute. Doc says nothing happens if ignored. Pg.17")
                elif self._is_delete_atribute(gcmd):
                    pass  # print("Delete atribute. Doc says nothing happens if ignored. Pg.17")
            elif self._is_aperture_definition(gcmd):
                pass  # print("Aperture Definition")
            elif self._is_transformation_state_command(gcmd):
                if self._is_load_polarity(gcmd):
                    pass  # print("LOAD POLARITY")
            elif self._is_set_current_apperture(gcmd):
                pass  # print("Seteaza apertura curenta")
            elif self._is_operation(gcmd):
                if self._is_interpolation_linear(gcmd):  # -- Draw to point -- # Returns a G01 G-CODE
                    x_coord = int(gcmd[1:gcmd.find('Y')]) / 10 ** self.x_decdig
                    y_coord = int(gcmd[gcmd.find('Y') + 1:gcmd.find('D')]) / 10 ** self.y_decdig
                    return (f"G01 X{x_coord} Y{y_coord};")
                elif self._is_move(gcmd):  # -- Free movement to point -- # Returns a G-CODE
                    x_coord = int(gcmd[1:gcmd.find('Y')])/10**self.x_decdig
                    y_coord = int(gcmd[gcmd.find('Y')+1:gcmd.find('D')])/10**self.y_decdig
                    return(f"G00 X{x_coord} Y{y_coord};")
                elif self._is_flash(gcmd):
                    pass  # print("D03: FLASH-uieste Apertura")
            elif self._is_interpolation_state_command(gcmd):
                if self._is_linear_interpolation_g01(gcmd):
                    pass  # print("LI G01")
                elif self._is_circular_interpolation_g02(gcmd):
                    pass  # print("CI G02")
                elif self._is_circular_interpolation_g03(gcmd):
                    pass  # print("CI G03")
                elif self._is_circular_interpolation_g75(gcmd):
                    pass  # print("CI G75")
            elif self._is_EOF(gcmd):
                pass # print(self.atrfile_dict)
                return("M30;")
            else:
                print("UNIDENTIFIED COMMAND: WARNING. UNKNOWN BEHAVIOR IF IGNORED")
