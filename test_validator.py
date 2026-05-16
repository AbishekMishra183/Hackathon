"""
UAReady Email Validator — Test Suite
Covers all mandatory hackathon test cases + edge cases.
"""
from email_validator import validate_email
from domain_validator import validate_domain

GREEN = "\033[92m"
RED   = "\033[91m"
RESET = "\033[0m"
BOLD  = "\033[1m"


def run_test(label, email, expect_valid, extra_checks=None):
    result = validate_email(email)
    ok = result.is_valid == expect_valid
    status = f"{GREEN}PASS{RESET}" if ok else f"{RED}FAIL{RESET}"
    mark = "✅" if expect_valid else "❌"
    expected = "VALID" if expect_valid else "INVALID"
    actual   = "VALID" if result.is_valid else "INVALID"
    print(f"  [{status}] {mark} {label!r}")
    if not ok:
        print(f"         Expected {expected}, got {actual}")
        if result.errors:
            for e in result.errors:
                print(f"         Error: {e}")
    if ok and extra_checks:
        for attr, expected_val in extra_checks.items():
            actual_val = getattr(result, attr, None)
            check_ok = actual_val == expected_val
            check_status = f"{GREEN}✓{RESET}" if check_ok else f"{RED}✗{RESET}"
            print(f"         {check_status} {attr} = {actual_val!r} (expected {expected_val!r})")
    return ok


def run_domain_test(label, domain, expect_valid, extra_checks=None):
    result = validate_domain(domain)
    ok = result.is_valid == expect_valid
    status = f"{GREEN}PASS{RESET}" if ok else f"{RED}FAIL{RESET}"
    mark = "✅" if expect_valid else "❌"
    print(f"  [{status}] {mark} Domain: {label!r}")
    if not ok:
        print(f"         Expected {'VALID' if expect_valid else 'INVALID'}, got {'VALID' if result.is_valid else 'INVALID'}")
        if result.errors:
            for e in result.errors: print(f"         Error: {e}")
    if ok and extra_checks:
        for attr, expected_val in extra_checks.items():
            actual_val = getattr(result, attr, None)
            check_ok = actual_val == expected_val
            check_status = f"{GREEN}✓{RESET}" if check_ok else f"{RED}✗{RESET}"
            print(f"         {check_status} {attr} = {actual_val!r} (expected {expected_val!r})")
    return ok


def main():
    all_pass = []

    print(f"\n{BOLD}═══ UAReady Email Validator — Test Suite ═══{RESET}\n")

    # ── Section 1: Mandatory hackathon VALID cases ─────────────────────────
    print(f"{BOLD}1. MANDATORY VALID CASES (must all pass){RESET}")
    all_pass += [
        run_test(
            "Nepali script (राम@नेपाल.नेपाल)",
            "राम@नेपाल.नेपाल",
            expect_valid=True,
            extra_checks={
                "is_eai": True,
                "smtputf8_required": True,
                "is_nepal_domain": True,
            }
        ),
        run_test(
            "Chinese script (用户@例子.公司)",
            "用户@例子.公司",
            expect_valid=True,
            extra_checks={"is_eai": True, "smtputf8_required": True}
        ),
        run_test(
            "Greek script (θσερ@εχαμπλε.ψομ)",
            "θσερ@εχαμπλε.ψομ",
            expect_valid=True,
            extra_checks={"is_eai": True, "smtputf8_required": True}
        ),
    ]

    # ── Section 2: Mandatory hackathon INVALID cases ───────────────────────
    print(f"\n{BOLD}2. MANDATORY INVALID CASES (must all pass){RESET}")
    all_pass += [
        run_test("Leading dot in domain (abc@.com)",       "abc@.com",             expect_valid=False),
        run_test("Missing local-part (@gmail.com)",        "@gmail.com",            expect_valid=False),
        run_test("Consecutive dots in domain (..com)",     "user@domain..com",      expect_valid=False),
        run_test("Truncated ACE label (xn--)",             "user@xn--",             expect_valid=False),
        run_test("Consecutive dots in IDN domain",         "राम@नेपाल..नेपाल",     expect_valid=False),
    ]

    # ── Section 3: Additional valid cases ─────────────────────────────────
    print(f"\n{BOLD}3. ADDITIONAL VALID CASES{RESET}")
    all_pass += [
        run_test("Standard ASCII",               "user@example.com",    expect_valid=True),
        run_test("Punycode domain (xn--l2bey1c2b)", "user@xn--l2bey1c2b.xn--l2bey1c2b", expect_valid=True),
        run_test("Subdomains",                   "a@b.c.example.com",   expect_valid=True),
        run_test("Plus sign in local-part",      "user+tag@example.com",expect_valid=True),
        run_test("Underscore in local-part",     "user_name@example.com",expect_valid=True),
        run_test("Mixed IDN + ASCII local",      "user@münchen.de",     expect_valid=True),
    ]

    # ── Section 4: Additional invalid cases ───────────────────────────────
    print(f"\n{BOLD}4. ADDITIONAL INVALID CASES{RESET}")
    all_pass += [
        run_test("Empty string",                 "",                    expect_valid=False),
        run_test("No @ symbol",                  "notanemail",          expect_valid=False),
        run_test("Leading dot in local-part",    ".user@example.com",   expect_valid=False),
        run_test("Trailing dot in local-part",   "user.@example.com",   expect_valid=False),
        run_test("Double dot in local-part",     "us..er@example.com",  expect_valid=False),
        run_test("Only @",                       "@",                   expect_valid=False),
        run_test("Space only",                   "   ",                 expect_valid=False),
    ]

    # ── Section 5: Domain validator unit tests ─────────────────────────────
    print(f"\n{BOLD}5. DOMAIN VALIDATOR UNIT TESTS{RESET}")
    all_pass += [
        run_domain_test("नेपाल.नेपाल", "नेपाल.नेपाल", expect_valid=True,
                        extra_checks={"is_idn": True, "is_nepal_tld": True,
                                      "punycode_form": "xn--l2bey1c2b.xn--l2bey1c2b"}),
        run_domain_test("example.com", "example.com", expect_valid=True,
                        extra_checks={"is_idn": False, "punycode_form": "example.com"}),
        run_domain_test("xn--l2bey1c2b.xn--l2bey1c2b (pre-encoded)", "xn--l2bey1c2b.xn--l2bey1c2b",
                        expect_valid=True, extra_checks={"is_nepal_tld": True}),
        run_domain_test("Consecutive dots", "example..com", expect_valid=False),
        run_domain_test("Leading dot",      ".example.com", expect_valid=False),
        run_domain_test("Trailing dot",     "example.com.", expect_valid=False),
        run_domain_test("xn-- alone",       "xn--",         expect_valid=False),
        run_domain_test("Single label",     "example",      expect_valid=False),
    ]

    # ── Summary ────────────────────────────────────────────────────────────
    passed = sum(all_pass)
    total  = len(all_pass)
    failed = total - passed
    print(f"\n{BOLD}{'═'*45}{RESET}")
    print(f"  Result: {GREEN}{passed} passed{RESET}  {(RED+str(failed)+' failed'+RESET) if failed else ''} / {total} total")
    if failed == 0:
        print(f"  {GREEN}{BOLD}All tests passed ✅{RESET}")
    else:
        print(f"  {RED}{BOLD}{failed} test(s) failed ❌{RESET}")
    print()


if __name__ == "__main__":
    main()
