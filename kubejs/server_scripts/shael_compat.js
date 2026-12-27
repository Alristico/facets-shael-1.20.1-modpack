// Shael uses Polymorph for competing crafting outputs, including disks and tools.
// Never remove entire storage tiers solely because another mod has a similar item.
ServerEvents.tags('item', event => {
  ;['ventium', 'horizonite', 'falsite'].forEach(metal => {
    const id = 'blue_skies:'
    event.add('forge:ingots/' + metal, id + metal + '_ingot')
    event.add('forge:nuggets/' + metal, id + metal + '_nugget')
    event.add('forge:raw_materials/' + metal, id + 'raw_' + metal)
    event.add('forge:storage_blocks/' + metal, id + metal + '_block')
    event.add('forge:storage_blocks/raw_' + metal, id + 'raw_' + metal + '_block')
  })
})

ServerEvents.recipes(event => {
  // Preserve special Botania logs when converting ordinary wood to sticks.
  event.remove({id: 'enderio:stick'})
  const lumber = Ingredient.of('#minecraft:logs').subtract(
    Ingredient.of(['#botania:dreamwood_logs', '#botania:livingwood_logs']))
  event.shaped('16x minecraft:stick', ['L', 'L'], {L: lumber}).id('shael:sticks_from_logs')

  // One selector per installed XP source. The wool is consumed in both machines.
  const selectors = {
    magenta: 'industrialforegoing:essence',
    light_blue: 'mob_grinding_utils:fluid_xp',
    lime: 'reliquary:xp_juice_still',
    pink: 'sophisticatedcore:xp_still'
  }
  Object.keys(selectors).forEach(color => {
    const selector = {item: 'minecraft:' + color + '_wool'}
    const output = {amount: 250, fluid: selectors[color]}
    const xp = 'forge:experience'
    event.custom({
      type: 'create:mixing', results: [output],
      ingredients: [selector, {amount: 250, fluidTag: xp}]
    }).id('shael:xp/mix_' + color)
    event.custom({
      type: 'thermal:brewer', result: output,
      ingredients: [selector, {amount: 250, fluid_tag: xp}]
    }).id('shael:xp/brew_' + color)
  })
})
