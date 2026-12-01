/**
 * TITLE: WILSY OS International Applicant Telephone Control
 * VERSION: v1.0.3-HR19-UK-NUMBERING-PLAN-REPAIR
 * AUTHORITY: WILSY OS Core Governance
 * EPITOME: Accessible worldwide country calling-code selection and valid E.164 applicant contact.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrApplicantPhoneField.jsx
 * COLLABORATION / OWNERSHIP: Hiring applicant intake and protected EOS applicant profile.
 * CERTIFICATION / UPDATE DATE: 2026-12-01
 * CHANGELOG: v1.0.3-HR19-UK-NUMBERING-PLAN-REPAIR recognizes Guernsey, Jersey and Isle of Man numbers within the UK +44 numbering plan without weakening other country-region checks.
 * HISTORICAL CHANGELOG: v1.0.2-HR19-SHARED-DIAL-REGION-GUARD rejects cross-region numbers sharing a calling prefix and retains selected country while searching.
 * HISTORICAL CHANGELOG: v1.0.1-HR19-COUNTRY-DIAL-CONSISTENCY rejects nonmatching international calling codes.
 * HISTORICAL CHANGELOG: v1.0.0-HR19-INTERNATIONAL-APPLICANT-CONTACT adds searchable ISO countries,
 * native calling-code metadata, strict E.164 normalization and readable inline validation.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA; ITU-T E.164.
 * SECURITY / PRIVACY POSTURE: Does not transmit phone to lookup providers or log PII.
 * TENANT BOUNDARY: Pure browser-only input; EOS owns tenant-scoped encrypted storage.
 * AUTHORITY BOUNDARY: Country choice never asserts identity, location, consent or hiring authority.
 * FINANCIAL AUTHORITY BOUNDARY: None.
 */
import React, {useMemo, useState} from 'react';
import {getCountries, getCountryCallingCode, parsePhoneNumberFromString} from 'libphonenumber-js/max';

const countryNames = new Intl.DisplayNames(['en'], {type:'region'});
const countries = getCountries().map(code=>({
  code,
  name:countryNames.of(code)||code,
  dial:'+'+getCountryCallingCode(code),
})).sort((a,b)=>a.name.localeCompare(b.name));

/**
 * @description Return the only allowed persisted telephone representation, or empty if optional.
 * @param {string} raw - Applicant supplied local or international telephone digits.
 * @param {string} region - ISO 3166-1 alpha-2 country chosen by the operator.
 * @returns {string|null} Valid canonical E.164 number; null means invalid.
 */
export function normalizeApplicantPhone(raw, region) {
  const input=String(raw||'').trim();
  if(!input)return '';
  if(!/^[+\d\s().-]+$/.test(input)||!countries.some(country=>country.code===region))return null;
  const parsed=parsePhoneNumberFromString(input,region,{extract:false});
  return parsed?.isValid()
    && parsed.countryCallingCode===getCountryCallingCode(region)
    && (!parsed.country || parsed.country===region
      || (region==='GB' && ['GG','JE','IM'].includes(parsed.country)))
    && /^\+[1-9]\d{1,14}$/.test(parsed.number)
    ? parsed.number : null;
}

/**
 * @description Render a compact searchable country selector plus locally validated number.
 * @param {{country:string,value:string,onCountryChange:function,onChange:function}} props - Candidate form state.
 * @returns {React.ReactElement} Optional international applicant telephone controls.
 */
export default function HrApplicantPhoneField({country,value,onCountryChange,onChange}) {
  const [search,setSearch]=useState('');
  const [touched,setTouched]=useState(false);
  const available=useMemo(()=>{
    const needle=search.trim().toLocaleLowerCase();
    return !needle?countries:countries.filter(item=>
      item.code===country
      ||item.name.toLocaleLowerCase().includes(needle)
      ||item.code.toLocaleLowerCase().includes(needle)
      ||item.dial.includes(needle));
  },[search,country]);
  const selected=countries.find(item=>item.code===country);
  const normalized=normalizeApplicantPhone(value,country);
  const invalid=Boolean(value?.trim())&&normalized===null;
  return <div className="wilsyApplicantPhone" role="group" aria-labelledby="wilsy-applicant-phone-title">
    <div className="wilsyApplicantPhoneHeading">
      <strong id="wilsy-applicant-phone-title">Phone number</strong>
      <span>Optional</span>
    </div>
    <div className="wilsyApplicantPhoneControls">
      <div className="wilsyApplicantCountry">
        <label htmlFor="wilsy-applicant-country-search">Find country or calling code</label>
        <input id="wilsy-applicant-country-search" type="search" autoComplete="off"
          placeholder="Search country or + code" value={search}
          onChange={event=>setSearch(event.target.value)}
          aria-controls="wilsy-applicant-country" />
        <select id="wilsy-applicant-country" aria-label="Phone country and calling code"
          value={selected&&available.some(item=>item.code===selected.code)?selected.code:''}
          onChange={event=>{
            if(!event.target.value)return;
            onCountryChange(event.target.value);
            setSearch('');
            setTouched(false);
          }}>
          <option value="">{available.length?'Select a country':'No matching countries'}</option>
          {available.map(item=><option key={item.code} value={item.code}>
            {item.name} ({item.dial})
          </option>)}
        </select>
      </div>
      <div className="wilsyApplicantNumber">
        <label htmlFor="wilsy-candidate-phone">Applicant phone</label>
        <div className="wilsyApplicantNumberGroup">
          <span aria-hidden="true">{selected?.dial||'+'}</span>
          <input id="wilsy-candidate-phone" type="tel" inputMode="tel"
            autoComplete="off" maxLength={32} value={value||''}
            placeholder="National phone number" onBlur={()=>setTouched(true)}
            aria-invalid={touched&&invalid}
            aria-describedby="wilsy-applicant-phone-help"
            onChange={event=>{onChange(event.target.value);setTouched(true);}} />
        </div>
      </div>
    </div>
    <p id="wilsy-applicant-phone-help" role={invalid&&touched?'alert':undefined}
      className={invalid&&touched?'wilsyApplicantPhoneError':'wilsyApplicantPhoneHelp'}>
      {invalid&&touched?'Check this number for the selected country. It cannot be saved until valid.'
        :normalized?'International number ready for secure storage.':
        'Choose the applicant’s country; enter their number without typing the calling code. Leave blank if unavailable.'}
    </p>
  </div>;
}

/* ARTIFACT: client/src/components/hr/HrApplicantPhoneField.jsx
 * VERSION: v1.0.3-HR19-UK-NUMBERING-PLAN-REPAIR
 * AUTHORITY BOUNDARY: Telephone input is contact data, never identity or consent proof.
 * TENANT POSTURE: EOS performs all source-backed tenant authorization and storage.
 * FAIL-CLOSED POSTURE: Invalid nonempty number is blocked instead of silently discarded.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
