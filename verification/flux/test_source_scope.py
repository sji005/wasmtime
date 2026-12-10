"""Exact allowlist controls for moving the existing logical definition."""

import unittest
from unittest.mock import patch
from check_sources import specification_only, baseline_source


class DefinitionScopeTests(unittest.TestCase):
    inner = '#![cfg_attr(flux, flux::defs {\n    fn fd_read_vm_allocation(epoch: int, instance: int, index: int) -> runtime::vm::VMMemoryDefinition;\n})]'

    def test_exact_inner_and_outer_definition(self):
        for text in (self.inner, self.inner.replace('#![', '#[', 1)):
            self.assertTrue(specification_only(text))

    def test_changed_definitions_rejected(self):
        for text in (self.inner, self.inner.replace('#![', '#[', 1)):
            for before, after in (('fd_read_vm_allocation', 'another_function'),
                                  ('index: int', 'index: bool'),
                                  ('VMMemoryDefinition;', 'VMMemoryDefinition; axiom unsound() { true }'),
                                  ('VMMemoryDefinition;', 'VMMemoryDefinition { true };')):
                with self.subTest(before=before, inner=text.startswith('#!')):
                    self.assertFalse(specification_only(text.replace(before, after)))


class CreatedSourceScopeTests(unittest.TestCase):
    def test_new_source_requires_baseline_absence(self):
        with patch('check_sources.git',return_value=b'') as git:
            self.assertEqual(baseline_source('revision','new.rs',created=True),'')
            git.assert_called_once_with('ls-tree','--name-only','revision','--','new.rs')

    def test_existing_source_cannot_be_registered_as_new(self):
        with patch('check_sources.git',return_value=b'existing.rs\n'):
            with self.assertRaisesRegex(AssertionError,'already exists'):
                baseline_source('revision','existing.rs',created=True)

    def test_original_source_still_uses_exact_git_blob(self):
        with patch('check_sources.git',return_value=b'original\r\n') as git:
            self.assertEqual(baseline_source('revision','existing.rs'),'original\n')
            git.assert_called_once_with('show','revision:existing.rs')


if __name__ == '__main__':
    unittest.main()
