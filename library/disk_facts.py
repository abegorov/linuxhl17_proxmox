#!/usr/bin/python
# -*- coding: utf-8 -*-

"""
Ansible disk_facts module to gather facts about disks and signatures.
https://docs.ansible.com/ansible/latest/dev_guide/developing_modules_general.html
"""

# AnsibleModule does not support pyright:
# pyright: basic, reportGeneralTypeIssues=false, reportMissingImports=false
###############################################################################


import json
from ansible.module_utils.basic import AnsibleModule
from typing import Any
###############################################################################


DOCUMENTATION = r'''
---
module: disk_facts
short_description: Gather detailed disk and signature facts
description:
    - This module uses 'lsblk' and 'wipefs' to gather information about block devices.
    - It returns two sets of facts: 'disk_facts_lsblk' and 'disk_facts_sigs'.
    - Must be run with root privileges (become: yes) to access 'wipefs' data.
author:
    - Egorov Andrey Borisovich (@abegorov on GitHub)
notes:
    - Requires 'util-linux' package (for lsblk and wipefs).
    - Best used on Linux distributions.
requirements:
    - lsblk (from util-linux)
    - wipefs (from util-linux)
options: {}
'''

EXAMPLES = r'''
# Basic usage in a playbook
- name: Gather custom disk facts
  become: true
  disk_facts:

- name: Print all gathered lsblk facts
  ansible.builtin.debug:
    var: ansible_facts.disk_facts_lsblk

- name: Print all gathered disk signatures
  ansible.builtin.debug:
    var: ansible_facts.disk_facts_sigs
'''
###############################################################################


# Module init:
module = AnsibleModule(
    argument_spec={},
    supports_check_mode=True
)
###############################################################################


def get_command_json_output(bin_name: str, args: list[str], node: str) -> Any:
  """Helper to run a command and return a specific JSON node."""

  bin_path = [module.get_bin_path(bin_name, required=True)] + args
  rc, stdout, stderr = module.run_command(bin_path)
  if rc != 0:
      module.fail_json(msg=f'{bin_name} failed', rc=rc, stdout=stdout,
                       stderr=stderr)
  try:
      data = json.loads(stdout)
      return data.get(node, [])
  except (ValueError, KeyError) as e:
      module.fail_json(msg=f'Failed to parse {bin_name} output: {str(e)}',
                       stdout=stdout)
###############################################################################


def main() -> None:
    lsblk_facts = get_command_json_output(
        'lsblk',
        ['--all', '--output-all', '--list', '--json'],
        'blockdevices'
    )
    devs = ['/dev/' + d['kname'] for d in lsblk_facts]
    wipefs_facts = get_command_json_output(
        'wipefs',
        ['--no-act', '--json'] + devs,
        'signatures'
    ) if devs else []
    return module.exit_json(
        changed=False,
        ansible_facts={
            'disk_facts_lsblk': lsblk_facts,
            'disk_facts_sigs': wipefs_facts,
        }
    )
###############################################################################


if __name__ == '__main__':
    main()
