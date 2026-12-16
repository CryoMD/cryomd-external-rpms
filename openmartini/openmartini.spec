%global martini_openmm_commit 216e62b26c4ee6cea7ed21e20ec84fffe97a101c
%global debug_package %{nil}
%global _build_id_links none
%global __strip /bin/true
%global __requires_exclude_from ^%{_libexecdir}/openmartini/.*$

Name:           openmartini
Version:        1.0.0
Release:        1%{?dist}
Summary:        OpenMM system builder for Martini models

License:        GPL-3.0-or-later AND LGPL-3.0-or-later AND Apache-2.0 AND MIT AND BSD-3-Clause
URL:            https://github.com/CryoMD/cs_reader
Source0:        %{url}/archive/refs/heads/main.tar.gz

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  git
BuildRequires:  patchelf
BuildRequires:  python3.11
BuildRequires:  python3.11-devel
BuildRequires:  python3.11-pip

Requires:       glibc
Requires:       libgcc
Requires:       libstdc++

%description
openmartini runs Martinize 2 to generate a coarse-grained PDB and topology
and serializes the Martini 2.2 or Martini 3 model as an OpenMM system.
The standalone executable bundles Python, OpenMM, Martinize 2, and the
force-field data needed by both modes.

%prep
%autosetup -n cs_reader-main

%build
python3.11 -m venv build-venv
build-venv/bin/python -m pip install --upgrade pip
build-venv/bin/python -m pip install \
    nuitka \
    ordered-set \
    zstandard \
    openmm==8.5.1 \
    vermouth==0.15.0 \
    "git+https://github.com/maccallumlab/martini_openmm.git@%{martini_openmm_commit}"

# The compiled entry point imports Martinize 2 directly.
cp build-venv/bin/martinize2 martinize2_entry.py
SITE_PACKAGES="$(build-venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')"
OPENMM_PLUGIN_DIR="$(find build-venv -type f -name libOpenMMCPU.so -printf '%%h\n' -quit)"
test -n "${OPENMM_PLUGIN_DIR}"

env CPPFLAGS="" CFLAGS="-O2" CXXFLAGS="-O2" LDFLAGS="" \
    build-venv/bin/python -m nuitka \
        --standalone \
        --deployment \
        --lto=no \
        --static-libpython=no \
        --output-dir=build-nuitka \
        --output-filename=openmartini \
        --include-package=openmm \
        --include-package-data=openmm \
        --include-module=martinize2_entry \
        --include-distribution-metadata=vermouth \
        --include-data-dir="${SITE_PACKAGES}/vermouth/data=vermouth/data" \
        --include-data-files=martini.itp=martini.itp \
        --include-data-files=martini_v3.0.0.itp=martini_v3.0.0.itp \
        openmartini.py

install -d build-nuitka/openmartini.dist/openmm_plugins
cp -a "${OPENMM_PLUGIN_DIR}/." build-nuitka/openmartini.dist/openmm_plugins/

%install
install -d "%{buildroot}%{_libexecdir}/openmartini" "%{buildroot}%{_bindir}"
cp -a build-nuitka/openmartini.dist/. "%{buildroot}%{_libexecdir}/openmartini/"
ln -s ../libexec/openmartini/openmartini "%{buildroot}%{_bindir}/openmartini"

%check
export PYTHONNOUSERSITE=1
unset PYTHONPATH PYTHONHOME

APPDIR="%{buildroot}%{_libexecdir}/openmartini"
export OPENMM_PLUGIN_DIR="${APPDIR}/openmm_plugins"
test -f "${OPENMM_PLUGIN_DIR}/libOpenMMCPU.so"
test -s "${APPDIR}/martini.itp"
test -s "${APPDIR}/martini_v3.0.0.itp"

OPENMARTINI="%{buildroot}%{_bindir}/openmartini"
"${OPENMARTINI}" --help

SITE_PACKAGES="$(build-venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')"
FIXTURE="${SITE_PACKAGES}/vermouth/tests/data/integration_tests/tier-0/mini-protein2_helix/aa.pdb"
for force_field in martini22 martini3001; do
    mkdir -p "test-${force_field}"
    (
        cd "test-${force_field}"
        "${OPENMARTINI}" --xml system.xml -f "${FIXTURE}" -o system.top -x system.pdb \
            -ff "${force_field}" -ss C -noscfix
        test -s system.xml
        test -s system.top
        test -s system.pdb
    )
done
cmp "${APPDIR}/martini_v3.0.0.itp" test-martini3001/martini_v3.0.0.itp

%files
%{_bindir}/openmartini
%{_libexecdir}/openmartini/

%changelog
* Wed Dec 16 2026 Benjamin Gallois - 1.0.0-1
- Initial RPM package
