classdef test_compare_results_rev1 < matlab.unittest.TestCase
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
        function same_folders(tc)
            p = tc.pair(); r = compare_results_rev1(p(1), p(2));
            tc.verifyEmpty(tc.bad(r)); tc.verifyEqual(height(r), 10);  % x n s.a s.b s.code_sha256 t.Var1 t.Var2 c, z.csv, z.kml
        end
        function one_bit(tc)
            p = tc.pair(); tc.plant(fullfile(p(2), "siteA", "r.mat"), @(q) setfield(q, "x", [1.5 + eps(1.5) NaN Inf; 4 5 6]));
            r = tc.bad(compare_results_rev1(p(1), p(2)));
            tc.verifyEqual(r.status, "differs"); tc.verifyEqual(r.n_diff, 1); tc.verifyEqual(r.max_abs, eps(1.5));
            r = tc.bad(compare_results_rev1(p(1), p(2), tol_abs=1e-9)); tc.verifyEqual(r.status, "within_tol");
        end
        function nan_moved_beats_tolerance(tc)
            r = compare_results_rev1([1 NaN], [NaN 1], tol_abs=100); tc.verifyEqual(r.status, "nan_moved");
        end
        function inf_change(tc)
            r = compare_results_rev1([1 Inf], [1 -Inf], tol_abs=100); tc.verifyEqual(r.status, "differs"); tc.verifyEqual(r.max_abs, Inf);
        end
        function integers_ignore_tolerance(tc)
            r = compare_results_rev1(int32(7), int32(8), tol_abs=5); tc.verifyEqual(r.status, "differs");
            r = compare_results_rev1(intmax("int64"), intmax("int64") - 1, tol_abs=5); tc.verifyEqual(r.status, "differs"); tc.verifyEqual(r.n_diff, 1);
        end
        function class_size_names(tc)
            r = compare_results_rev1(struct(a=1, b=[1 2], c=1), struct(a=single(1), b=[1;2], d=1));
            tc.verifyEqual(sort(r.status), sort(["only_old"; "only_new"; "class"; "size"]));
        end
        function cells(tc)
            r = compare_results_rev1({1, "a", 3}, {1, "b", 4}); tc.verifyEqual(r.where, ["value{2}"; "value{3}"]);
            r = compare_results_rev1({1}, {int8(1)}); tc.verifyEqual(r.status, "class");
            r = compare_results_rev1({{1}}, {{int8(1)}}); tc.verifyEqual(r.status, "class");
        end
        function csv_text_and_header(tc)
            p = tc.pair(); writelines(["name,w"; "p,1.25"; "q,NaN"; "r,abd"], fullfile(p(2), "z.csv"));
            r = tc.bad(compare_results_rev1(p(1), p(2))); tc.verifyEqual(r.status, "differs"); tc.verifyEqual(r.n_diff, 2);
            writelines(["name,w"; "p,1.25"; "q,NaN"; "r,abc"], fullfile(p(2), "z.csv"));
            r = tc.bad(compare_results_rev1(p(1), p(2))); tc.verifyEqual(r.n_diff, 1);
            writelines(["name,v"; "p,1.35"; "q,NaN"; "r,abc"], fullfile(p(2), "z.csv"));
            r = tc.bad(compare_results_rev1(p(1), p(2))); tc.verifyEqual(r.max_abs, 0.1, AbsTol=1e-12);
            writelines(["name,v"; "p,1.25"; "q,3"; "r,abc"], fullfile(p(2), "z.csv"));
            r = tc.bad(compare_results_rev1(p(1), p(2), tol_abs=9)); tc.verifyEqual(r.status, "differs");
        end
        function missing_file_and_bytes(tc)
            p = tc.pair(); delete(fullfile(p(2), "siteA", "r.mat")); writelines("m", fullfile(p(2), "z.kml"));
            r = tc.bad(compare_results_rev1(p(1), p(2))); tc.verifyEqual(sort(r.status), ["only_old"; "unread"]);
        end
        function skip_is_shown(tc)
            p = tc.pair(); r = tc.bad(compare_results_rev1(p(1), p(2), skip="sha256")); tc.verifyEqual(r.status, "skipped");
        end
        function empty_folders_stop(tc)
            mkdir(fullfile(tc.D, "a")); mkdir(fullfile(tc.D, "b"));
            tc.verifyError(@() compare_results_rev1(fullfile(tc.D, "a"), fullfile(tc.D, "b")), "compare_results:Empty");
        end
    end
end
