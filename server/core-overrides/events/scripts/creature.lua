-- Spirebound: this is Canary 3.6.1's own data/events/scripts/creature.lua (copied whole, as party.lua is), with one
-- change: the game's PvP rules (lib/spirebound/pvp.lua SpirePvP.attackResult: towns, newbie protection, the first two
-- hours, level range, Sanctuary, arenas and sieges) are asked first. They used to sit only in an EventCallback
-- (creatureOnTargetCombat) whose answer Canary 3.6.1 ignores, so none of them held: on 2026-12-22 a level 40 killed a
-- level 15, a new climber and a player in the Estates (a town) with real swings on a test copy.
-- Second change (2026-12-27): shop finishers (scripts/spirebound/finisher.lua).
function Creature:onTargetCombat(target)
	if not self then
		return true
	end

	if SpireFinisher and target then -- shop finishers: a monster whose fall is held back hits nobody
		if SpireFinisher.held[self:getId()] then
			return RETURNVALUE_NOTPOSSIBLE
		end
		if self:isPlayer() then
			SpireFinisher.arm(self, target)
		end
	end

	if SpirePvP and SpirePvP.attackResult and target then
		local rv = SpirePvP.attackResult(self, target)
		if rv ~= RETURNVALUE_NOERROR then
			return rv
		end
	end

	if (target:isMonster() and self:isPlayer() and target:getMaster() == self) or (self:isMonster() and target:isPlayer() and self:getMaster() == target) then
		return RETURNVALUE_YOUMAYNOTATTACKTHISCREATURE
	end

	if not IsRetroPVP() or PARTY_PROTECTION ~= 0 then
		if self:isPlayer() and target:isPlayer() then
			local party = self:getParty()
			if party then
				local targetParty = target:getParty()
				if targetParty and targetParty == party then
					return RETURNVALUE_YOUMAYNOTATTACKTHISPLAYER
				end
			end
		end
	end

	if not IsRetroPVP() or ADVANCED_SECURE_MODE ~= 0 then
		if self:isPlayer() and target:isPlayer() then
			if self:hasSecureMode() then
				return RETURNVALUE_YOUMAYNOTATTACKTHISPLAYER
			end
		end
	end

	self:addEventStamina(target)
	return true
end

function Creature:onChangeOutfit(outfit)
	if self:isPlayer() then
		local familiarLookType = self:getFamiliarLooktype()
		if familiarLookType ~= 0 then
			for _, summon in pairs(self:getSummons()) do
				if summon:getType():familiar() then
					if summon:getOutfit().lookType ~= familiarLookType then
						summon:setOutfit({ lookType = familiarLookType })
					end
					break
				end
			end
		end
	end
	return true
end

function Creature:onDrainHealth(attacker, typePrimary, damagePrimary, typeSecondary, damageSecondary, colorPrimary, colorSecondary)
	if not self then
		return typePrimary, damagePrimary, typeSecondary, damageSecondary, colorPrimary, colorSecondary
	end

	if not attacker then
		return typePrimary, damagePrimary, typeSecondary, damageSecondary, colorPrimary, colorSecondary
	end

	return typePrimary, damagePrimary, typeSecondary, damageSecondary, colorPrimary, colorSecondary
end
