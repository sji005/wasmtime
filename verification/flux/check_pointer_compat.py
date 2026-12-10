"""Compare old and current production GuestPtr APIs with ordinary Rust, not Flux."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from probe_original import ROOT, HERE, TARGET


def pointer_section(source):
    start = source.index('#[repr(transparent)]\n', source.index('/// A *guest* pointer.'))
    end = source.index('pub fn run_in_dummy_executor', start)
    section = source[start:end]
    return re.sub(r'^\s*#\[cfg_attr\(flux,.*\n', '', section, flags=re.M)


def main():
    path = 'crates/wiggle/src/lib.rs'
    original = subprocess.check_output(['git', 'show', 'HEAD:' + path], cwd=ROOT, text=True)
    current = (ROOT / path).read_text()
    output = ROOT / 'artifacts/fd-read/pointer-compat'
    output.mkdir(parents=True, exist_ok=True)
    preamble = '''
use std::{fmt, marker::PhantomData};
#[derive(Debug)] pub enum GuestError { PtrOverflow }
pub trait GuestType: Sized { fn guest_size() -> u32; }
impl GuestType for u8 { fn guest_size() -> u32 { 1 } }
impl GuestType for u32 { fn guest_size() -> u32 { 4 } }
'''
    test = r'''
fn construct<T: ?Sized + Pointee>(raw: T::Pointer) -> GuestPtr<T> { GuestPtr::new(raw) }
fn offset<T: ?Sized + Pointee>(p: &GuestPtr<T>) -> T::Pointer { p.offset() }
fn cast<T: ?Sized + Pointee, U: ?Sized + Pointee<Pointer = T::Pointer>>(p: GuestPtr<T>) -> GuestPtr<U> { p.cast() }
fn traits<T: Send + Sync + Unpin + std::panic::UnwindSafe + std::panic::RefUnwindSafe>() {}
fn main() {
    traits::<GuestPtr<std::rc::Rc<u8>>>(); traits::<GuestPtr<[std::rc::Rc<u8>]>>(); traits::<GuestPtr<str>>();
    assert_eq!(std::mem::size_of::<GuestPtr<u8>>(),4);
    assert_eq!(std::mem::size_of::<GuestPtr<[u8]>>(),8);
    assert_eq!(std::mem::size_of::<GuestPtr<str>>(),8);
    assert_eq!(std::mem::align_of::<GuestPtr<[u8]>>(),std::mem::align_of::<(u32,u32)>());
    let values=[0,1,2,3,4,7,8,15,16,31,32,255,256,u32::MAX/4,u32::MAX/2,u32::MAX-4,u32::MAX-1,u32::MAX];
    for o in values {
        let scalar=construct::<u8>(o); assert_eq!(offset(&scalar),o);
        assert_eq!(format!("{scalar:?}"),format!("*guest {o:#x}"));
        for n in values {
            let p=construct::<[u8]>((o,n)); assert_eq!(offset(&p),(o,n));
            assert_eq!(p.offset_base(),o); assert_eq!(p.len(),n);
            assert_eq!(p.as_ptr().offset(),o); assert_eq!(scalar.as_array(n),p);
            let s:GuestPtr<str>=cast(p); assert_eq!(s.offset(),(o,n)); assert_eq!(s.as_bytes(),p);
            assert_eq!(format!("{s:?}"),format!("*guest {o:#x}/{n}"));
            let other=GuestPtr::<[u8]>::new((o,n)); assert_eq!(p.clone(),other);
        }
        for n in 0..8 {
            let p=GuestPtr::<[u32]>::new((o,n)); let mut iter=p.iter();
            assert_eq!(iter.len(),n as usize);
            for i in 0..n {
                let expected=i.checked_mul(4).and_then(|v|o.checked_add(v));
                let got=iter.next().unwrap(); assert_eq!(got.ok().map(|p|p.offset()),expected);
                assert_eq!(iter.len(),(n-i-1) as usize);
            }
            assert!(iter.next().is_none());
        }
    }
    println!("324 offset/length pairs; 144 overflow-aware iterator cases; generic API, casts, formatting, layout and auto traits passed");
}
'''
    report = {'claim': 'Ordinary Rust compatibility of extracted old/current production pointer bodies; GuestType/Error stubs only for isolation; not a production Flux proof',
              'old_revision': subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
              'current_source_sha256_lf': hashlib.sha256(current.encode()).hexdigest(), 'cases': []}
    for name, source in [('old',original),('current',current)]:
        section=pointer_section(source)
        # The new sealed conversion trait is imported at the original crate root.
        extra='use private::Storage as _;\n' if name=='current' else ''
        fixture=output/(name+'.rs'); fixture.write_text(preamble+extra+section+test)
        binary=output/name
        command=['rustc','--edition=2024','--target',TARGET,str(fixture),'-o',str(binary)]
        result=subprocess.run(command,cwd=ROOT,capture_output=True,text=True)
        log=result.stdout+result.stderr
        if result.returncode:
            (output/(name+'.log')).write_text(log)
            raise RuntimeError(name+' compatibility build failed: '+log[-5000:])
        result=subprocess.run([str(binary)],capture_output=True,text=True)
        log+=result.stdout+result.stderr
        (output/(name+'.log')).write_text(log)
        if result.returncode: raise RuntimeError(name+' compatibility execution failed: '+log[-3000:])
        print(name+': '+result.stdout.strip(),flush=True)
        report['cases'].append({'name':name,'fixture_sha256':hashlib.sha256(fixture.read_bytes()).hexdigest(),'command':command,'exit_code':result.returncode})
    report['status']='ordinary-compatibility-passed'
    (output/'result.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__': main()
