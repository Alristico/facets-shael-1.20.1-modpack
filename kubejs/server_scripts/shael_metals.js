// Shael metalworking. A route requires both ends in the pack's unification map.
// Keep native machine recipes when they already provide the same conversion.
ServerEvents.recipes(event => {
  const metals = 'aluminum brass bronze constantan copper electrum enderium gold invar iridium iron lead lumium nickel osmium platinum signalum silver steel tin uranium zinc falsite horizonite ventium'.split(' ')
  metals.forEach(metal => {
    function part(group) {
      const key = 'forge:' + group + (group === 'storage_blocks/raw_' ? '' : '/') + metal
      const first = Ingredient.of('#' + key).getFirst()
      if (first.isEmpty()) return null
      const preferred = AlmostUnified.getPreferredItemForTag(key)
      return { tag: key, item: String(preferred.isEmpty() ? first.id : preferred.id) }
    }

    const bar = part('ingots')
    if (!bar) return
    const sheet = part('plates')
    const block = part('storage_blocks')
    const ore = part('raw_materials')
    const bulk = part('storage_blocks/raw_')
    function route(name, from, to, cost, yieldCount, mold, die) {
      if (!from || !to) return
      const feed = { tag: from.tag }
      const product = { item: to.item, count: yieldCount }
      function offer(machine, body) {
        const filter = { type: machine, input: '#' + from.tag, output: '#' + to.tag }
        if (event.countRecipes(filter) > 0) return
        body.type = machine
        event.custom(body).id('shael:' + machine.replace(':', '/') + '/' + metal + '/' + name)
      }
      if (mold) {
        offer('immersiveengineering:metal_press', {
          energy: 2400, mold: 'immersiveengineering:mold_' + mold,
          input: cost === 1 ? feed : { base_ingredient: feed, count: cost },
          result: yieldCount === 1 ? {item: to.item} : {base_ingredient: {item: to.item}, count: yieldCount}
        })
      }
      if (die) {
        offer('thermal:press', {
          ingredients: [{tag: from.tag, count: cost}, {item: 'thermal:press_' + die + '_die'}],
          result: [product]
        })
      }
      if (name === 'plate') {
        offer('thermal:press', {ingredient: feed, result: [product]})
        offer('create:pressing', {ingredients: [feed], results: [product]})
      }
      if (name === 'rod' || name === 'wire_from_sheet') {
        offer('createaddition:rolling', {input: feed, result: product})
      }
    }
    route('plate', bar, sheet, 1, 1, 'plate')
    route('gear', bar, part('gears'), 4, 1, 'gear', 'gear')
    route('rod', bar, part('rods'), 1, 2, 'rod')
    const wire = part('wires')
    route('wire', bar, wire, 1, 2, 'wire')
    route('wire_from_sheet', sheet, wire, 1, 2)
    function compact(label, small, large) {
      route('pack_' + label, small, large, 9, 1, 'packing_9', 'packing_3x3')
      route('unpack_' + label, large, small, 1, 9, 'unpacking', 'unpacking')
    }
    compact('nuggets', part('nuggets'), bar)
    compact('ingots', bar, block)
    compact('raw', ore, bulk)
    if (bulk && block) {
      ;['smelting', 'blasting'].forEach(method => {
        const kind = 'minecraft:' + method
        if (event.countRecipes({type: kind, input: '#' + bulk.tag}) === 0) {
          event.custom({type: kind, ingredient: {tag: bulk.tag}, result: block.item,
            cookingtime: method === 'blasting' ? 900 : 1800, experience: 6.3
          }).id('shael:' + method + '/bulk_' + metal)
        }
      })
    }
  })
})
