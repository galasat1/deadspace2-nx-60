#!/usr/bin/env python3
"""va_plugin_rong_ds2.py [--tra] : Dead Space 2 - (1) rw::audio::core::PlugIn::Event1 goi vtable cua plugin da bi thu hoi (vtable = 0) -> sap luc nap man
 (rex_crash.log 26/12/2026 16:17, Play2 -> Event1, doc dia chi khach 4). Vtable khong phai con tro hop le -> bo qua lan goi, ghi log.
 (2) cho sap: neu ban build co ds_sap_thoat (chi ban do) thi thoat tien trinh thay vi diagAbort."""
import os, sys, shutil
R = os.path.expanduser('~/ds_nx/ds2-nx/'); A = R + 'deadspace2/src/ds2_audio.cpp'; X = R + 'sdk/src/core/exception_handler_switch.cpp'
if '--tra' in sys.argv:
    for p in (A, X): shutil.copyfile(p + '.goc_plugin', p); os.utime(p)
    sys.exit('da tra')
def va(p, f):
    t = open(p).read()
    if 'ds2_plugin_rong' in t: print('co san', p); return
    n = f(t); assert n != t, p
    if not os.path.exists(p + '.goc_plugin'): shutil.copyfile(p, p + '.goc_plugin')
    open(p, 'w').write(n); print('DA VA', p)
va(A, lambda t: t.rstrip('\n') + '''

// ds2_plugin_rong (Me 26/12/2026, tools/lsfg/ports/ds/va_plugin_rong_ds2.py): a voice recycled while its container is
// still being set up leaves a plug-in whose vtable is 0; the event call then read guest 0x4 and the game died.
REX_EXTERN(__imp__rw__audio__core__PlugIn__Event1);
REX_EXTERN(rw__audio__core__PlugIn__Event1) {
  const uint32_t plugin = ctx.r3.u32;
  const uint32_t vtable = plugin ? rex::memory::load_and_swap<uint32_t>(REX_RAW_ADDR(plugin)) : 0;
  if (vtable < 0x82000000u || vtable >= 0x84000000u || (vtable & 3)) {
    static std::atomic<uint32_t> so_lan{0};
    const uint32_t n = so_lan.fetch_add(1) + 1;
    if (n <= 8 || (n & 0xFF) == 0) {
      REXLOG_WARN("[audio] ds2_plugin_rong: plugin {:08X} vtable {:08X} su kien {} tu {:08X}, bo qua (lan {})", plugin, vtable, ctx.r4.u32, uint32_t(ctx.lr), n);
    }
    return;
  }
  __imp__rw__audio__core__PlugIn__Event1(ctx, base);
}
''')
k = '  diagAbortWithResult(MAKERESULT(Module_Libnx, 102));'
def g(t):
    assert t.count(k) == 1; t = t.replace(k, '  if (ds_sap_thoat) ds_sap_thoat();  // ds2_plugin_rong: ban do\n' + k); i = t.index('#include'); return t[:i] + 'extern "C" __attribute__((weak)) void ds_sap_thoat(void);  // ds2_plugin_rong: chi ban do dinh nghia\n' + t[i:]
va(X, g)
