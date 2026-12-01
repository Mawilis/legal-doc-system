/**
 * TITLE: WILSY HR19 international applicant telephone intake certification
 * VERSION: v1.0.1-HR19-COUNTRY-LOCKED-INPUT-TEST
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Verify worldwide calling code selection, E.164 normalization,
 * optional input, malformed number denial and mounted candidate contact controls.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrApplicantPhoneField.test.jsx
 * COLLABORATION / OWNERSHIP: HrApplicantPhoneField; Hiring candidate intake.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.0.1-HR19-COUNTRY-LOCKED-INPUT-TEST rejects international numbers with a calling code different from the selected country.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-INTERNATIONAL-PHONE-RENDER-TEST covers country picker,
 * strict phone parsing and browser-visible correction without sending personal data.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; E.164.
 * SECURITY / PRIVACY POSTURE: Synthetic phone fixture, zero remote lookup.
 * TENANT BOUNDARY: Component only; server retains tenant ownership.
 * AUTHORITY BOUNDARY: Phone formatting does not verify identity or consent.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import React from 'react';
import {describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent,within} from '@testing-library/react';
import HrApplicantPhoneField,{normalizeApplicantPhone} from '../../components/hr/HrApplicantPhoneField.jsx';

function Harness(){
  const [country,setCountry]=React.useState('ZA');
  const [number,setNumber]=React.useState('');
  return <div><HrApplicantPhoneField country={country} value={number}
    onCountryChange={setCountry} onChange={setNumber}/>
    <output data-testid="canonical-number">{String(normalizeApplicantPhone(number,country))}</output>
  </div>;
}

describe('HR19 Fortune-grade global applicant telephone',()=>{
  it('normalizes South African national phone numbers to E.164 without manual +27',()=>{
    expect(normalizeApplicantPhone('082 123 4567','ZA')).toBe('+27821234567');
    expect(normalizeApplicantPhone('+27 82 123 4567','ZA')).toBe('+27821234567');
  });

  it('supports UK and US numbers using their actual country calling codes',()=>{
    expect(normalizeApplicantPhone('07911 123456','GB')).toBe('+447911123456');
    expect(normalizeApplicantPhone('202 555 0123','US')).toBe('+12025550123');
  });

  it('keeps optional phone absent and rejects malformed contact instead of silently dropping it',()=>{
    expect(normalizeApplicantPhone('','ZA')).toBe('');
    expect(normalizeApplicantPhone('   ','ZA')).toBe('');
    expect(normalizeApplicantPhone('123','ZA')).toBeNull();
    expect(normalizeApplicantPhone('<script>','ZA')).toBeNull();
    expect(normalizeApplicantPhone('0821234567','XX')).toBeNull();
    expect(normalizeApplicantPhone('+44 7911 123456','ZA')).toBeNull();
  });

  it('offers searchable countries and previews a validated number',()=>{
    render(<Harness/>);
    expect(screen.getByRole('combobox',{name:'Phone country and calling code'}))
      .toHaveValue('ZA');
    fireEvent.change(screen.getByRole('textbox',{name:'Applicant phone'}),{
      target:{value:'082 123 4567'},
    });
    expect(screen.getByTestId('canonical-number')).toHaveTextContent('+27821234567');
    expect(screen.getByText('International number ready for secure storage.')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Find country or calling code'),{
      target:{value:'United Kingdom'},
    });
    const selector=screen.getByRole('combobox',{name:'Phone country and calling code'});
    expect(within(selector).getByRole('option',{name:/United Kingdom \(\+44\)/})).toBeInTheDocument();
    fireEvent.change(selector,{target:{value:'GB'}});
    expect(screen.getByRole('combobox',{name:'Phone country and calling code'}))
      .toHaveValue('GB');
    fireEvent.change(screen.getByRole('textbox',{name:'Applicant phone'}),{
      target:{value:'07911 123456'},
    });
    expect(screen.getByTestId('canonical-number')).toHaveTextContent('+447911123456');
  });

  it('shows readable corrective text for invalid numbers without guessing a country',()=>{
    render(<Harness/>);
    fireEvent.change(screen.getByRole('textbox',{name:'Applicant phone'}),{
      target:{value:'123'},
    });
    expect(screen.getByRole('alert')).toHaveTextContent('Check this number');
    expect(screen.getByRole('textbox',{name:'Applicant phone'})).toHaveAttribute('aria-invalid','true');
    expect(screen.getByTestId('canonical-number')).toHaveTextContent('null');
  });
});

/* ARTIFACT: client/src/__tests__/components/hrApplicantPhoneField.test.jsx
 * VERSION: v1.0.1-HR19-COUNTRY-LOCKED-INPUT-TEST
 * AUTHORITY BOUNDARY: No stored IAM or applicant approval inferred.
 * TENANT POSTURE: Pure client normalization; EOS remains actual source.
 * FAIL-CLOSED POSTURE: Bad optional numbers cannot be sent as raw strings.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
