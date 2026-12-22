local r = game.ServerStorage.DevCmd:Invoke("sum") local k = {} for id in r do table.insert(k, tonumber(id)) end table.sort(k)
local o = {} for _, id in k do table.insert(o, id .. "=" .. r[tostring(id)]) end return table.concat(o, " ")
