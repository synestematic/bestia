import unittest

from bestia.output import FString, Row, ansi_sgr_seq


class NestedFStringTests(unittest.TestCase):
    def test_interpolated_artist_inherits_background_and_restores_parent(self):
        artist = FString('Oasis', fg='red')
        label = FString(f'[{artist}] Wonderwall', fg='black', bg='white')
        palette = ansi_sgr_seq('white', 10) + ansi_sgr_seq('black')
        reset = ansi_sgr_seq('reset')
        self.assertEqual(len(label), 18)
        self.assertEqual(str(label), palette + '[' + ansi_sgr_seq('red') + 'Oasis'
                         + reset + palette + '] Wonderwall' + reset)

    def test_appended_children_restore_each_enclosing_style(self):
        bold = ansi_sgr_seq('bold')
        blue = ansi_sgr_seq('blue')
        green = ansi_sgr_seq('green')
        reset = ansi_sgr_seq('reset')
        child = FString('a', fg='blue')
        child.append(FString('b', fx=['bold']))
        child.append('c')
        parent = FString(child, fg='green')
        parent.append('d')
        self.assertEqual(str(parent), green + blue + 'a' + bold + 'b' + reset
                         + green + blue + 'c' + reset + green + 'd' + reset)

    def test_row_crops_styled_child_without_leaking_color(self):
        child = FString('Oasis', fg='red')
        row = Row(FString(f'[{child}]'), FString('!', size=1), size=4)
        self.assertEqual(str(row), '[' + ansi_sgr_seq('red') + 'Oa'
                         + ansi_sgr_seq('reset') + '!')


class FStringSizeTests(unittest.TestCase):
    def test_append_grows_to_visible_width(self):
        field = FString()
        field.append('a')
        field.append(FString('bc', fg='blue'))
        self.assertEqual(field.size, 3)
        self.assertEqual(str(field), 'a' + ansi_sgr_seq('blue') + 'bc' + ansi_sgr_seq('reset'))

    def test_fixed_width_survives_append(self):
        field = FString('abc', size=3)
        field.append('d')
        self.assertEqual((field.size, str(field)), (3, 'abc'))

    def test_size_assignment_switches_modes(self):
        for natural_size in (None, 0):
            with self.subTest(natural_size=natural_size):
                field = FString('ab')
                field.size = 2
                field.append('c')
                self.assertEqual(str(field), 'ab')
                field.size = natural_size
                self.assertEqual(field.size, 3)
                field.append('d')
                self.assertEqual((field.size, str(field)), (4, 'abcd'))
