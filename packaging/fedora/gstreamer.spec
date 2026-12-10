
%{!?project_version: %global project_version 1.29.2}
%{!?commit: %global commit 0000000000000000000000000000000000000000}
%{!?shortcommit: %global shortcommit %(echo %{commit} | cut -c1-7)}
%{!?snapshot_release: %global snapshot_release 1.git%{shortcommit}}
%{!?pipewire_version: %global pipewire_version %(rpm -q --qf '%%{VERSION}' pipewire-libs 2>/dev/null | grep -E '^[0-9]+\.[0-9]+\.[0-9]+$' || echo 1.6.12)}

# Let rpmbuild download Source1 itself, so CI needs no extra fetch step
%undefine _disable_source_fetch

Name:           gstreamer
Version:        %{project_version}
Release:        %{snapshot_release}%{?dist}
Summary:        GStreamer multimedia framework with camera preview support
License:        LGPL-2.0-or-later
URL:            https://gitlab.freedesktop.org/gstreamer/gstreamer
Source0:        %{name}-%{commit}.tar.gz
# Fedora 45 ffmpeg removed AV_CODEC_ID_V308/V408/V410 (skip-list entries only)
Patch0:         libav-ffmpeg-removed-codec-ids.patch
# GitHub mirror of gitlab.freedesktop.org/pipewire/pipewire (same tags);
Source1:        https://github.com/PipeWire/pipewire/archive/%{pipewire_version}/pipewire-%{pipewire_version}.tar.gz

BuildRequires:  meson >= 1.4
BuildRequires:  ninja-build
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig
BuildRequires:  python3-devel
BuildRequires:  flex
BuildRequires:  bison
BuildRequires:  gettext-devel
BuildRequires:  glib2-devel >= 2.62
BuildRequires:  alsa-lib-devel
BuildRequires:  libjpeg-turbo-devel
BuildRequires:  libpng-devel
BuildRequires:  zlib-devel
BuildRequires:  bzip2-devel
BuildRequires:  libgudev-devel
BuildRequires:  wayland-devel
BuildRequires:  wayland-protocols-devel
BuildRequires:  libdrm-devel
BuildRequires:  mesa-libEGL-devel
BuildRequires:  mesa-libGLES-devel
BuildRequires:  gtk3-devel

# Additional codec support
BuildRequires:  ffmpeg-free-devel
BuildRequires:  mpg123-devel
BuildRequires:  flac-devel
BuildRequires:  libogg-devel
BuildRequires:  libvorbis-devel
BuildRequires:  opus-devel

# PipeWire GStreamer plugin (pipewiresrc / pipewiresink)
BuildRequires:  dbus-devel
BuildRequires:  patchelf
BuildRequires:  pipewire-libs

Requires:       glib2 >= 2.62
# libgstpipewire.so loads the system libpipewire-0.3.so.0
Requires:       pipewire-libs >= %{pipewire_version}

%description
GStreamer %{version} built from the advait-0/gstreamer h264-on-1.29.2 source tree at
commit %{commit}. Installed under /opt/gstreamer for validation.

%package devel
Summary: Development files for %{name}
Requires: %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and pkg-config files.

%prep
%autosetup -p1 -n %{name}-%{commit} -a 1

%build
export CCACHE_DISABLE=1

meson setup builddir \
  --prefix=/opt/gstreamer \
  --libdir=lib64 \
  --buildtype=release \
  -Dauto_features=disabled \
  -Dbase=enabled \
  -Dgood=enabled \
  -Dbad=enabled \
  -Dlibav=enabled \
  -Dugly=disabled \
  -Ddoc=disabled \
  -Dtests=disabled \
  -Dtools=enabled \
  -Dexamples=disabled \
  -Dintrospection=disabled \
  -Dgstreamer:check=enabled \
  -Dgst-libav:doc=disabled \
  -Dgstreamer:dbghelp=disabled \
  -Dgobject-introspection:doctool=disabled \
  \
  -Dgst-plugins-base:encoding=enabled \
  -Dgst-plugins-base:playback=enabled \
  -Dgst-plugins-base:alsa=enabled \
  -Dgst-plugins-base:app=enabled \
  -Dgst-plugins-base:audioconvert=enabled \
  -Dgst-plugins-base:audioresample=enabled \
  -Dgst-plugins-base:audiorate=enabled \
  -Dgst-plugins-base:videorate=enabled \
  -Dgst-plugins-base:videoconvertscale=enabled \
  -Dgst-plugins-base:typefind=enabled \
  -Dgst-plugins-base:ogg=enabled \
  -Dgst-plugins-base:vorbis=enabled \
  -Dgst-plugins-base:opus=enabled \
  -Dgst-plugins-base:gl=enabled \
  -Dgst-plugins-base:drm=enabled \
  -Dgst-plugins-base:volume=enabled \
  \
  -Dgst-plugins-good:autodetect=enabled \
  -Dgst-plugins-good:v4l2=enabled \
  -Dgst-plugins-good:gtk3=enabled \
  -Dgst-plugins-good:jpeg=enabled \
  -Dgst-plugins-good:png=enabled \
  -Dgst-plugins-good:matroska=enabled \
  -Dgst-plugins-good:avi=enabled \
  -Dgst-plugins-good:isomp4=enabled \
  -Dgst-plugins-good:rtp=enabled \
  -Dgst-plugins-good:udp=enabled \
  -Dgst-plugins-good:id3demux=enabled \
  -Dgst-plugins-good:mpg123=enabled \
  -Dgst-plugins-good:wavparse=enabled \
  -Dgst-plugins-good:flac=enabled \
  -Dgst-plugins-good:audioparsers=enabled \
  -Dgst-plugins-good:multifile=enabled \
  -Dgst-plugins-good:videocrop=enabled \
  \
  -Dgst-plugins-bad:wayland=enabled \
  -Dgst-plugins-bad:kms=enabled \
  -Dgst-plugins-bad:gtk3=enabled \
  -Dgst-plugins-bad:drm=enabled \
  -Dgst-plugins-bad:v4l2codecs=enabled \
  -Dgst-plugins-bad:camerabin2=enabled \
  -Dgst-plugins-bad:videoparsers=enabled

meson compile -C builddir %{?_smp_mflags}

export PKG_CONFIG_PATH=$PWD/builddir/meson-uninstalled${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}

meson setup pwbuild pipewire-%{pipewire_version} \
  --prefix=/opt/gstreamer \
  --libdir=lib64 \
  --buildtype=release \
  -Dauto_features=disabled \
  -Dgstreamer=enabled \
  -Dgstreamer-device-provider=enabled \
  -Dsession-managers=[] \
  -Dexamples=disabled \
  -Dtests=disabled \
  -Dinstalled_tests=disabled \
  -Dman=disabled \
  -Ddocs=disabled

# Build only the plugin (and the libpipewire/SPA bits it links), not all of PipeWire
meson compile -C pwbuild %{?_smp_mflags} gstpipewire

%install
DESTDIR=%{buildroot} meson install -C builddir

install -m 0755 pwbuild/src/gst/libgstpipewire.so \
  %{buildroot}/opt/gstreamer/lib64/gstreamer-1.0/libgstpipewire.so
patchelf --remove-rpath %{buildroot}/opt/gstreamer/lib64/gstreamer-1.0/libgstpipewire.so

required_plugins="
libgstplayback.so
libgstalsa.so
libgstapp.so
libgstaudioconvert.so
libgstaudioresample.so
libgstaudiorate.so
libgstvolume.so
libgstvideoconvertscale.so
libgstvideorate.so
libgsttypefindfunctions.so

libgstogg.so
libgstvorbis.so
libgstopus.so

libgstwavparse.so
libgstflac.so
libgstmpg123.so
libgstaudioparsers.so
libgstid3demux.so

libgstjpeg.so
libgstpng.so
libgstmatroska.so
libgstavi.so
libgstisomp4.so

libgstvideo4linux2.so
libgstv4l2codecs.so
libgstcamerabin.so
libgstvideoparsersbad.so

libgstwaylandsink.so
libgstkms.so
libgstgtk.so
libgstgtkwayland.so

libgstlibav.so

libgstpipewire.so
"

for plugin in $required_plugins; do
    test -f %{buildroot}/opt/gstreamer/lib64/gstreamer-1.0/$plugin || {
        echo "FATAL: Missing plugin: $plugin"
        exit 1
    }
done

install -d %{buildroot}%{_sysconfdir}/profile.d
cat > %{buildroot}%{_sysconfdir}/profile.d/gstreamer.sh <<'EOF'
if [ -z "${_COMET_GSTREAMER_SETUP_DONE:-}" ]; then
  export PATH=/opt/gstreamer/bin${PATH:+:$PATH}
  export PKG_CONFIG_PATH=/opt/gstreamer/lib64/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}
  export GST_PLUGIN_PATH=/opt/gstreamer/lib64/gstreamer-1.0${GST_PLUGIN_PATH:+:$GST_PLUGIN_PATH}
  export GST_PLUGIN_PATH_1_0=/opt/gstreamer/lib64/gstreamer-1.0${GST_PLUGIN_PATH_1_0:+:$GST_PLUGIN_PATH_1_0}
  export GST_PLUGIN_SCANNER=/opt/gstreamer/libexec/gstreamer-1.0/gst-plugin-scanner
  export GST_PLUGIN_SCANNER_1_0=/opt/gstreamer/libexec/gstreamer-1.0/gst-plugin-scanner
  export _COMET_GSTREAMER_SETUP_DONE=1
fi
EOF

install -d %{buildroot}%{_sysconfdir}/ld.so.conf.d
cat > %{buildroot}%{_sysconfdir}/ld.so.conf.d/gstreamer.conf <<'EOF'
/opt/gstreamer/lib64
EOF

%files
%license LICENSE
/opt/gstreamer/
%exclude /opt/gstreamer/include
%exclude /opt/gstreamer/include/*
%exclude /opt/gstreamer/lib64/pkgconfig
%exclude /opt/gstreamer/lib64/pkgconfig/*
%exclude /opt/gstreamer/lib64/*.so
%{_sysconfdir}/profile.d/gstreamer.sh
%{_sysconfdir}/ld.so.conf.d/gstreamer.conf

%files devel
/opt/gstreamer/include/
/opt/gstreamer/lib64/pkgconfig/
/opt/gstreamer/lib64/*.so

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%changelog
* Thu Dec 10 2026 Advait <advaitd@mechasystems.com>
- Build PipeWire GStreamer plugin (pipewiresrc/pipewiresink) against this tree
  from PipeWire matching the system pipewire-libs version

* Thu Dec 10 2026 Dhruvesh <dhruveshb@mechasystems.com>
- Parametrize version and commit for CI builds on Fedora 45
- Add patch for gst-libav to build against Fedora 45 ffmpeg
- Enable gstreamer check library (-Dgstreamer:check) and disable gst-libav docs

* Thu Dec 10 2026 Advait <advaitd@mechasystems.com>
- Source based on h264-on-1.29.2 (35b2d52):
  - Revert "glupload: dmabuf: Add missing texture target check"
  - v4l2codecs: Remove duplicate struct declarations
  - v4l2codecs: allocator: Free buffers on detach to avoid leak
  - v4l2codecs: encoder: Reset buffer state at encoder close
  - v4l2codecs: encoder: Properly check index when importing buffer
  - codecs: h264encoder: Use dedicated presentation frame number
  - codecs: h264encoder: Reset last keyframe on stop

* Tue Jul 21 2026 Dhruvesh <dhruveshb@mechasystems.com>
- Enable libav plugin
- Enable Vorbis, Opus, FLAC, WAV and mpg123 plugins
- Enable audio parser and container plugins
- Enable V4L2, CameraBin and video parser plugins
- Enable Wayland, KMS and GTK sinks
- Add required multimedia BuildRequires
- Add plugin installation validation
- Fix validation for video4linux2 and waylandsink plugins
