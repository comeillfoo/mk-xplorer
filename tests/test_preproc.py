#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import unittest


from mk_xplorer.preproc import read_logical_line, remove_comments


class TestReadLogicalLine(unittest.TestCase):
    def test_empty(self):
        actual = list(read_logical_line([]))
        self.assertListEqual([], actual)


    def test_copy(self):
        expected = [ 'a', 'b', 'c' ]
        actual = list(read_logical_line(expected))
        self.assertListEqual(expected, actual)


    def test_single_line(self):
        actual = list(read_logical_line(['a\\', 'b']))
        self.assertListEqual(['a b'], actual)


    def test_unsplitted_long_line(self):
        expected = ['a\\\\', 'b']
        actual = list(read_logical_line(expected))
        self.assertListEqual(expected, actual)


    def test_only_unsplitted_line(self):
        actual = list(read_logical_line(['a\\']))
        self.assertListEqual(['a'], actual)


    def test_overescaped_single_line(self):
        actual = list(read_logical_line(['a\\\\\\', 'b']))
        self.assertListEqual(['a\\\\ b'], actual)


    def test_condense_left(self):
        actual = list(read_logical_line(['           \\', 'a']))
        self.assertListEqual([' a'], actual)


    def test_condense_right(self):
        actual = list(read_logical_line(['a\\', '             b']))
        self.assertListEqual(['a b'], actual)


class TestRemoveComments(unittest.TestCase):
    def test_copy(self):
        expected = 'a'
        actual = remove_comments(expected)
        self.assertEqual(expected, actual)


    def test_unescaped_comment(self):
        with self.subTest('no prefix'):
            actual = remove_comments('# some comment')
            self.assertEqual('', actual)

        with self.subTest('prefix before comment'):
            actual = remove_comments('a# some comment')
            self.assertEqual('a', actual)
