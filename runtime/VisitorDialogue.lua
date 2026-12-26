-- Only visitor dialogue is localized. Leave existing adapters alone.
local function install()
    local pal = ProjectALife
    local text = pal and pal.VisitorText
    local io = pal and pal.FileIO
    if not text or not text.adapters or text.adapters.reader ~= nil then return end
    if not io or type(io.modReader) ~= "function" or type(getTextOrNull) ~= "function" then return end

    text.adapters.reader = function(modId, path)
        local reader = io.modReader(modId, path)
        local file = string.match(path, "^alife_runtime/visitors/([%w_]+)%.alife$")
        if not reader or not file or modId ~= "ProjectALifeNPCs" then return reader end
        local block = nil
        local proxy = {}
        function proxy:readLine()
            local line = reader:readLine()
            if not line then return line end
            if string.match(line, "^%S") then
                local kind, id = string.match(line, "^(%a+) ([%w_.]+)$")
                block = nil
                if kind == "node" or kind == "pool" or kind == "question" then
                    block = file .. "_" .. kind .. "_" .. id
                end
            elseif block then
                local prefix, field = string.match(line, "^(%s+(t%.[%w_.]+)%s+)")
                if field then
                    local key = "IGUI_PALRU_" .. string.gsub(block .. "_" .. field, "%.", "_")
                    local ok, value = pcall(getTextOrNull, key)
                    if ok and type(value) == "string" and value ~= key and
                       string.match(value, "%S") and not string.find(value, "[\r\n]") then
                        return prefix .. value
                    end
                end
            end
            return line
        end
        function proxy:close()
            if reader.close then reader:close() end
        end
        return proxy
    end
end

install()
if Events and Events.OnGameBoot then Events.OnGameBoot.Add(install) end
