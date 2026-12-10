import unittest

from check_fd_read_path import check_iovec_reader_coverage


class IovecCoverageTests(unittest.TestCase):
    def sample(self):
        paths=['<p1::types::Iovec as wiggle::GuestType>::'+name for name in ('read','guest_size','guest_align')]
        paths+=['trace::__CALLSITE','trace::__CALLSITE::META']
        return {'functions':[{'def_path':p} for p in paths]}, 'summary. 100 functions processed: 5 checked; 97 trusted; 0 ignored.'

    def test_exact_three_and_statics(self):
        timings,log=self.sample()
        self.assertEqual(check_iovec_reader_coverage(timings,log)['tracing_static_entries'],2)

    def test_wrong_revision_duplicate_or_missing(self):
        for kind in ('p0','duplicate','missing'):
            with self.subTest(kind=kind):
                timings,log=self.sample()
                if kind=='p0': timings['functions'][0]['def_path']=timings['functions'][0]['def_path'].replace('p1','p0')
                elif kind=='duplicate': timings['functions'].append(timings['functions'][0])
                else: timings['functions'].pop(0)
                with self.assertRaises(RuntimeError): check_iovec_reader_coverage(timings,log)

    def test_ignored_or_miscounted(self):
        for old,new in [('0 ignored','1 ignored'),('5 checked','6 checked'),('97 trusted','96 trusted')]:
            timings,log=self.sample()
            with self.assertRaises(RuntimeError): check_iovec_reader_coverage(timings,log.replace(old,new))


if __name__=='__main__': unittest.main()
