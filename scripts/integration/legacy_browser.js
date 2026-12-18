async page => {
  await page.goto('http://localhost:5175/')
  page.setDefaultTimeout(5000)
  const button=name=>page.getByRole('button',{name,exact:true})
  const click=async name=>{
    if(['Separate approver','Overseas buyer','Reset demo'].includes(name))
      await button('Open role menu').click()
    await button(name).first().click()
  }
  const absent=async name=>{
    if(await button(name).count()) throw Error('Unexpected action '+name)
  }
  await page.locator('.theme-toggle').first().click()
  await click('Launch interactive demo')
  await page.locator('.metrics').getByText('V01',{exact:true}).waitFor()
  await click('Submit proposed V02')
  await absent('Approve V02')
  await click('Separate approver')
  await absent('Submit proposed V02')
  await page.locator('.reject-btn').click()
  await page.locator('.metrics').getByText('V01',{exact:true}).waitFor()
  await click('Reset demo')
  if(await page.locator('.drawer-close').isVisible()) await page.locator('.drawer-close').click()
  await click('Submit proposed V02')
  await click('Separate approver')
  await click('Approve V02')
  await click('Overseas buyer')
  for(const [version,result] of [['V01','Revalidation required'],['V02','Current version confirmed']]){
    await page.locator('select').selectOption(version)
    await page.locator('.verification-form button').click()
    await page.locator('.verification-banner').getByText(result,{exact:true}).waitFor()
  }
  if(await page.locator('.audit-item').count()<3) throw Error('Missing audit history')
  await page.setViewportSize({width:390,height:844})
  await click('Open role menu')
  await click('Exporter requester')
  await page.locator('.metrics').getByText('V02',{exact:true}).waitFor()
  return 'Passed requester, approver, buyer, rejection, reset, approval, version checks, audit and mobile menu'
}
