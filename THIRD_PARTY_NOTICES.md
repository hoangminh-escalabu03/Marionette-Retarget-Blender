# Third-party provenance and license information

## Marionette for Blender

- Base: supplied Marionette for Blender **38.7.2** package, previously customized
  for Mixamo presets and offline retarget.
- Upstream author declared in `marionette/__init__.py`: **Marionette ApS**.
- Upstream product URL declared by that module: https://marionettemocap.com/
- No LICENSE file, SPDX identifier or copyright/license notice was found in
  the supplied Marionette source tree during packaging.
- This repository does not invent a license for upstream code. No repository-wide
  MIT/GPL license is asserted here. Add the actual upstream terms and retain
  required notices once their source is available.

## Diffeomorphic BVH Retargeter

- Reference used: supplied `retarget_bvh-version_5_2_0` source tree.
- Files compared: `known_rigs/mhx.json`, `known_rigs/mhx2.json`, `t_pose.py`,
  `retarget.py`, and supporting rig detection/evaluation code.
- Python source headers in that supplied tree identify **Thomas Larsson** and
  **GPL-2.0-or-later**.
- This repository contains the Marionette customization, not the full BVH addon.
  Do not interpret this notice as assigning GPL to the separate Marionette base.
- Tests can compare against a user-provided BVH source directory; that dependency
  is not bundled into the release or repository archive.

## Personal test assets

The Genesis 9 MHX test scene, animation clip, DAZ character/clothing assets,
render previews and corrected `.blend` are intentionally excluded from this
repository package. Tests requiring that scene need a local fixture.

## Scope of this package

This is an unofficial local customization. Existing upstream names, authorship
metadata and product links are retained. Release revision names describe these
modifications and do not imply upstream endorsement.
