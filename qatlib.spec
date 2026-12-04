%define major 4

%define libname	%mklibname %{name} %{major}
%define devname	%mklibname -d %{name}

Name:             qatlib
Version:          26.02.0
Release:          1
Summary:          Intel QuickAssist user space library
Group:            System/Libraries
# The entire source code is released under BSD.
# For a breakdown of inbound licenses see the INSTALL file.
License:          BSD and (BSD or GPLv2)
URL:              https://github.com/intel/qatlib
Source0:          https://github.com/intel/qatlib/archive/%{version}/%{name}-%{version}.tar.gz
Source1:          qatlib.sysusers
# aarch64 is 64-bit, but the non-x86_64 fallback is 32-bit x86 assembly.
Patch0:           qatlib-26.02.0-aarch64.patch

BuildRequires:	slibtool
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  autoconf-archive
BuildRequires:  make
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:	pkgconfig(numa)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(zlib)
%ifarch x86_64 znver1
BuildRequires:  nasm
%endif
Requires:       %{libname} = %{EVRD}

%description
Intel QuickAssist Technology (Intel QAT) provides hardware acceleration
for offloading security, authentication and compression services from the
CPU, thus significantly increasing the performance and efficiency of
standard platform solutions.

Its services include symmetric encryption and authentication,
asymmetric encryption, digital signatures, RSA, DH and ECC, and
lossless data compression.

This package provides user space libraries that allow access to
Intel QuickAssist devices and expose the Intel QuickAssist APIs.

%package -n %{libname}
Summary:        Library for Intel QuickAssist Technology (Intel QAT) provides hardware acceleration for offloading.
Group:          System/Libraries
Requires:       %{name} = %{EVRD}
Obsoletes:      %{mklibname %{name} 2} < %{version}

%description -n %{libname}
Intel QuickAssist Technology (Intel QAT) provides hardware acceleration
for offloading security, authentication and compression services from the
CPU, thus significantly increasing the performance and efficiency of
standard platform solutions.

%package -n %{devname}
Summary:       Headers and libraries for qatlib - Intel QuickAssist Technology.
Requires:       %{libname} = %{EVRD}
Requires:       %{name} = %{EVRD}

%description -n	%{devname}
This package contains headers and libraries required to build applications
that use the Intel QuickAssist APIs.

%prep
%autosetup -p1

%build
#export CC=gcc
#export CXX=g++
# LT_INIT is defined in slibtool's m4 directory, which aclocal does not search.
LIBTOOLIZE=slibtoolize autoreconf -vif -I %{_datadir}/slibtool
# The CRC assembler is x86 nasm. Other architectures use the C fallback.
# Sample programs are not packaged, and several of them use deprecated
# OpenSSL calls that are not part of the library.
%ifarch x86_64 znver1
%configure --disable-samples
%else
%configure --disable-fast-crc-in-assembler --disable-samples
%endif
# slibtool does not write a libtool script, so the old rpath edits of
# that script are dropped. The configure wrapper already disables rpath.
%make_build LIBTOOL=slibtool

%install
%make_install LIBTOOL=slibtool
rm -f %{buildroot}%{_libdir}/libqat.la %{buildroot}%{_libdir}/libusdm.la
rm -f %{buildroot}%{_mandir}/man7/cpa_sample_code.7*
install -D -m 644 %{SOURCE1} %{buildroot}%{_sysusersdir}/qat.conf

%files
%license LICENSE*
%{_sysusersdir}/qat.conf
%{_sbindir}/qatmgr
%{_sbindir}/qat_init.sh
%{_unitdir}/qat.service
%{_udevrulesdir}/99-qat-vfio.rules
%{_mandir}/man8/qat_init.sh.8*
%{_mandir}/man8/qatmgr.8*

%files -n %{libname}
%{_libdir}/libqat.so.%{major}*
%{_libdir}/libusdm.so.0*

%files -n %{devname}
%{_libdir}/libqat.so
%{_libdir}/libusdm.so
%{_libdir}/pkgconfig/*.pc
%{_includedir}/qat
