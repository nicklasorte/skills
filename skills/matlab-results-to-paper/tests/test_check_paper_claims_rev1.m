classdef test_check_paper_claims_rev1 < matlab.unittest.TestCase
    properties
        D
    end
    methods (TestMethodSetup)
        function folder(tc)
            tc.D = string(tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture).Folder);
        end
    end
    methods
        function p = pair(tc)
            p = [fullfile(tc.D, "old"), fullfile(tc.D, "new")];
            for f = p
                mkdir(fullfile(f, "siteA"));
                x = [1.5 NaN Inf; 4 5 6]; n = int32(7); s = struct(a=1, b="t", code_sha256="q"); t = table([1;2], ["u";"v"]);
                c = {1, "a"; [], missing};
                save(fullfile(f, "siteA", "r.mat"), "x", "n", "s", "t", "c");
                writelines(["name,v"; "p,1.25"; "q,NaN"; "r,abc"], fullfile(f, "z.csv"));
                writelines("k", fullfile(f, "z.kml"));
            end
        end
        function r = bad(~, r)
            r = r(r.status ~= "same", :);
        end
        function plant(~, f, fn)
            q = load(f); q = fn(q); save(f, "-struct", "q");
        end
        function p = claims(tc, rows)
            p = fullfile(tc.D, "claims.csv");
            writelines(["id,sentence,file,key_column,key,value_column,stat,scale,decimals"; rows], p);
        end
    end
    methods (Test)
        function claims_ok_stale_missing(tc)
            writelines(["site,km,p"; "A,1234.25,0.5"; "B,-2,0.25"], fullfile(tc.D, "z.csv"));
            f = fullfile(tc.D, "p.md");
            writelines("Site A reaches 1,234.3 km. Site B sits at " + char(8722) + "2 km. Total 2 sites, 25% and 99 more. Site A reaches 1,234.3 km again.", f);
            c = tc.claims(["a,Site A reaches {} km,z.csv,site,A,km,value,,1"; "b,Site B sits at {} km,z.csv,site,B,km,,,0"; ...
                "n,Total {} sites,z.csv,,,,count,,0"; "p,{}% and # more,z.csv,site,B,p,value,100,0"; "x,No such {} text,z.csv,site,A,km,value,,0"]);
            [r, u] = check_paper_claims_rev1(f, c, tc.D);
            tc.verifyEqual(r.status, ["ok"; "ok"; "ok"; "ok"; "missing"]); tc.verifyEqual(r.copies(1), 2);
            tc.verifyEqual(u.number, "99");
            writelines("Site A reaches 1,234.3 km. Site A reaches 1,250 km.", f);
            r = check_paper_claims_rev1(f, tc.claims("a,Site A reaches {} km,z.csv,site,A,km,value,,1"), tc.D);
            tc.verifyEqual(r.status, "stale"); tc.verifyEqual(r.paper, "1,234.3 / 1,250");
        end
        function claims_partial_number(tc)
            writelines(["site,v"; "A,5"], fullfile(tc.D, "z.csv")); f = fullfile(tc.D, "p.md"); writelines("It covers 56 sites and 5.5 km", f);
            r = check_paper_claims_rev1(f, tc.claims("a,It covers {},z.csv,site,A,v,value,,0"), tc.D); tc.verifyEqual(r.status, "stale");
        end
        function claims_bad_rows(tc)
            writelines(["site,v"; "A,5"; "A,6"; "B,NaN"], fullfile(tc.D, "z.csv")); f = fullfile(tc.D, "p.md"); writelines("x 5", f);
            tc.verifyError(@() check_paper_claims_rev1(f, tc.claims("a,x {},z.csv,site,A,v,value,,0"), tc.D), "paper_claims:Rows");
            tc.verifyError(@() check_paper_claims_rev1(f, tc.claims("a,x {},z.csv,site,B,v,value,,0"), tc.D), "paper_claims:Value");
            tc.verifyError(@() check_paper_claims_rev1(f, tc.claims("a,x {},z.csv,site,Q,v,count,,0"), tc.D), "paper_claims:Rows");
        end
    end
end
