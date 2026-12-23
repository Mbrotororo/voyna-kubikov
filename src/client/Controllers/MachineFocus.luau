-- Roblox считает дальность отрисовки, тени и чёткость от фокуса камеры, а не от самой камеры. Когда камеру ведём мы сами (техника, прицел,
-- зал), фокус оставался там, где игрок сел в машину: вдали от базы на среднем качестве пропадала вся земля. Поэтому каждый кадр ставим его рядом с камерой.
local Focus = { order = 76 }
function Focus.start()
	game:GetService("RunService"):BindToRenderStep("focus", Enum.RenderPriority.Last.Value, function()
		local cam = workspace.CurrentCamera
		if cam.CameraType == Enum.CameraType.Scriptable or (cam.Focus.Position - cam.CFrame.Position).Magnitude > 40 then cam.Focus = cam.CFrame * CFrame.new(0, 0, -12) end
	end)
end
return Focus
