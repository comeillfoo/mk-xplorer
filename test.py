#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import unittest


if __name__ == '__main__':
    suite = unittest.TestLoader().discover('tests', 'test_*.py')
    unittest.TextTestRunner().run(suite)
